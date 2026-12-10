// REFERENCE IMPLEMENTATION ONLY -- pre-lab setup section 3 (the 20%
// overbooking feature). REPLACES the existing file at
// src/main/java/com/breezewood/reservation/service/ReservationService.java
// only if you didn't finish building this feature in the pre-lab exercise;
// see Section 1's Readiness check for the full catch-up procedure.
//
// What changed from the starter version: book() now applies the overbooking
// formula (floor(publishedRooms * (1 + percentage/100))) instead of the
// strict capacity == publishedRooms cap, under a per-(propertyId, roomType)
// lock that covers the whole read-check-increment sequence (plan.md's
// concurrency guard), and logs every decision via BookingAuditLogger.
// getCapacity()/checkAvailability() are new -- the single source of truth
// the MCP tools (Section 2), the A2A interface (Section 5) and the new
// capacity endpoint all call, instead of each recomputing the formula
// themselves.
package com.breezewood.reservation.service;

import com.breezewood.reservation.client.InventoryClient;
import com.breezewood.reservation.exception.BookingRejectedException;
import com.breezewood.reservation.exception.PropertyNotFoundException;
import com.breezewood.reservation.exception.ReservationNotFoundException;
import com.breezewood.reservation.model.InventoryRecord;
import com.breezewood.reservation.model.ReservationRequest;
import com.breezewood.reservation.model.ReservationResponse;
import org.springframework.stereotype.Service;
import org.springframework.web.client.HttpClientErrorException;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.locks.ReentrantLock;

@Service
public class ReservationService {

    private final InventoryClient inventoryClient;
    private final OverbookingPolicyService policyService;
    private final BookingAuditLogger auditLogger;
    private final Map<String, ReservationResponse> reservations = new ConcurrentHashMap<>();
    private final Map<String, ReentrantLock> locks = new ConcurrentHashMap<>();
    private final AtomicInteger sequence = new AtomicInteger(100000);

    public ReservationService(InventoryClient inventoryClient,
                               OverbookingPolicyService policyService,
                               BookingAuditLogger auditLogger) {
        this.inventoryClient = inventoryClient;
        this.policyService = policyService;
        this.auditLogger = auditLogger;
    }

    public ReservationResponse book(ReservationRequest request) {
        ReentrantLock lock = lockFor(request.propertyId(), request.roomType());
        lock.lock();
        try {
            InventoryRecord inventory = lookupInventory(request.propertyId(), request.roomType());
            int percentage = policyService.getPercentage(request.propertyId());
            int capacity = capacityFor(inventory, percentage);
            int available = capacity - inventory.bookedRooms();

            if (request.rooms() > available) {
                auditLogger.rejected(request.propertyId(), request.roomType(), inventory,
                        percentage, capacity, request.rooms());
                throw new BookingRejectedException(
                        "Not enough available %s rooms at %s: %d requested, %d available"
                                .formatted(request.roomType(), request.propertyId(), request.rooms(), available));
            }

            inventoryClient.incrementBooked(request.propertyId(), request.roomType(), request.rooms());

            String reservationNumber = "BWR-" + sequence.getAndIncrement();
            ReservationResponse response = new ReservationResponse(
                    reservationNumber,
                    request.propertyId(),
                    request.roomType(),
                    request.rooms(),
                    request.guestName(),
                    request.checkIn(),
                    request.checkOut());

            reservations.put(reservationNumber, response);
            auditLogger.accepted(request.propertyId(), request.roomType(), inventory,
                    percentage, capacity, request.rooms(), reservationNumber);
            return response;
        } finally {
            lock.unlock();
        }
    }

    public ReservationResponse find(String reservationNumber) {
        ReservationResponse response = reservations.get(reservationNumber);
        if (response == null) {
            throw new ReservationNotFoundException("No reservation found with number " + reservationNumber);
        }
        return response;
    }

    public CapacityInfo getCapacity(String propertyId, String roomType) {
        InventoryRecord inventory = lookupInventory(propertyId, roomType);
        int percentage = policyService.getPercentage(propertyId);
        int capacity = capacityFor(inventory, percentage);
        int available = capacity - inventory.bookedRooms();
        return new CapacityInfo(inventory.publishedRooms(), inventory.bookedRooms(), percentage, capacity, available);
    }

    public AvailabilityInfo checkAvailability(String propertyId, String roomType, int rooms) {
        CapacityInfo capacityInfo = getCapacity(propertyId, roomType);
        return new AvailabilityInfo(rooms <= capacityInfo.available(), capacityInfo.available());
    }

    private int capacityFor(InventoryRecord inventory, int percentage) {
        return (int) Math.floor(inventory.publishedRooms() * (1 + percentage / 100.0));
    }

    private ReentrantLock lockFor(String propertyId, String roomType) {
        return locks.computeIfAbsent(propertyId + "|" + roomType, key -> new ReentrantLock());
    }

    private InventoryRecord lookupInventory(String propertyId, String roomType) {
        try {
            return inventoryClient.getInventory(propertyId, roomType);
        } catch (HttpClientErrorException.NotFound e) {
            throw new PropertyNotFoundException(
                    "Unknown property/room type: %s/%s".formatted(propertyId, roomType));
        }
    }

    public record CapacityInfo(int publishedRooms, int bookedRooms, int percentage, int capacity, int available) {}

    public record AvailabilityInfo(boolean canBook, int available) {}
}
