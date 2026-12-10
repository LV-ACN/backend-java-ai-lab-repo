// REFERENCE IMPLEMENTATION ONLY -- pre-lab setup section 3 (the 20%
// overbooking feature). NEW file -- drop into
// src/main/java/com/breezewood/reservation/controller/CapacityController.java
// only if you didn't finish building this feature in the pre-lab exercise;
// see Section 1's Readiness check for the full catch-up procedure.
package com.breezewood.reservation.controller;

import com.breezewood.reservation.service.ReservationService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

// Read-only -- no capacity math here. Delegates to ReservationService's
// getCapacity(), the same method the MCP tools (Section 2) and the A2A
// interface (Section 5) call, so every interface reports the same number.
@RestController
@RequestMapping("/api/properties")
public class CapacityController {

    private final ReservationService reservationService;

    public CapacityController(ReservationService reservationService) {
        this.reservationService = reservationService;
    }

    @GetMapping("/{propertyId}/rooms/{roomType}/capacity")
    public ReservationService.CapacityInfo capacity(@PathVariable String propertyId, @PathVariable String roomType) {
        return reservationService.getCapacity(propertyId, roomType);
    }
}
