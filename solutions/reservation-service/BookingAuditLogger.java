// REFERENCE IMPLEMENTATION ONLY -- pre-lab setup section 3 (the 20%
// overbooking feature). NEW file -- drop into
// src/main/java/com/breezewood/reservation/service/BookingAuditLogger.java
// only if you didn't finish building this feature in the pre-lab exercise;
// see Section 1's Readiness check for the full catch-up procedure.
package com.breezewood.reservation.service;

import com.breezewood.reservation.model.InventoryRecord;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

// One structured log line per booking decision, accepted or rejected,
// carrying every field an operator would need to explain the decision from
// the log alone (spec.md FR-6 / plan.md's Observability row).
@Component
public class BookingAuditLogger {

    private static final Logger log = LoggerFactory.getLogger(BookingAuditLogger.class);

    public void accepted(String propertyId, String roomType, InventoryRecord inventory,
                          int percentage, int capacity, int requestedRooms, String reservationNumber) {
        log.info("booking accepted propertyId={} roomType={} publishedRooms={} bookedRooms={} "
                        + "percentage={} capacity={} requestedRooms={} reservationNumber={}",
                propertyId, roomType, inventory.publishedRooms(), inventory.bookedRooms(),
                percentage, capacity, requestedRooms, reservationNumber);
    }

    public void rejected(String propertyId, String roomType, InventoryRecord inventory,
                          int percentage, int capacity, int requestedRooms) {
        log.info("booking rejected propertyId={} roomType={} publishedRooms={} bookedRooms={} "
                        + "percentage={} capacity={} requestedRooms={}",
                propertyId, roomType, inventory.publishedRooms(), inventory.bookedRooms(),
                percentage, capacity, requestedRooms);
    }
}
