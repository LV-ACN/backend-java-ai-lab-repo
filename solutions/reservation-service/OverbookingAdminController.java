// REFERENCE IMPLEMENTATION ONLY -- pre-lab setup section 3 (the 20%
// overbooking feature). NEW file -- drop into
// src/main/java/com/breezewood/reservation/controller/OverbookingAdminController.java
// only if you didn't finish building this feature in the pre-lab exercise;
// see Section 1's Readiness check for the full catch-up procedure.
package com.breezewood.reservation.controller;

import com.breezewood.reservation.service.OverbookingPolicyService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

// Runtime admin override of a property's overbooking percentage -- a
// separate operation from the booking flow itself (spec.md's Non-Goals).
@RestController
@RequestMapping("/api/admin/properties")
public class OverbookingAdminController {

    private final OverbookingPolicyService policyService;

    public OverbookingAdminController(OverbookingPolicyService policyService) {
        this.policyService = policyService;
    }

    @GetMapping("/{propertyId}/overbooking-percentage")
    public Map<String, Integer> getPercentage(@PathVariable String propertyId) {
        return Map.of("percentage", policyService.getPercentage(propertyId));
    }

    @PutMapping("/{propertyId}/overbooking-percentage")
    public ResponseEntity<Map<String, Object>> setPercentage(@PathVariable String propertyId,
                                                              @RequestBody Map<String, Integer> body) {
        try {
            int percentage = body.get("percentage");
            policyService.setPercentage(propertyId, percentage);
            return ResponseEntity.ok(Map.of("percentage", percentage));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }
}
