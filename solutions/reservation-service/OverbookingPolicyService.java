// REFERENCE IMPLEMENTATION ONLY -- pre-lab setup section 3 (the 20%
// overbooking feature). NEW file -- drop into
// src/main/java/com/breezewood/reservation/service/OverbookingPolicyService.java
// only if you didn't finish building this feature in the pre-lab exercise;
// see Section 1's Readiness check for the full catch-up procedure.
package com.breezewood.reservation.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

// Per-property runtime override of the overbooking percentage, falling back
// to the configured default (20). In-memory only -- overrides reset when
// reservation-service restarts, which is acceptable for this lab (spec.md's
// Non-Goals / plan.md's Assumptions and limits).
@Service
public class OverbookingPolicyService {

    private final int defaultPercentage;
    private final Map<String, Integer> overrides = new ConcurrentHashMap<>();

    public OverbookingPolicyService(@Value("${overbooking.default-percentage}") int defaultPercentage) {
        this.defaultPercentage = defaultPercentage;
    }

    public int getPercentage(String propertyId) {
        return overrides.getOrDefault(propertyId, defaultPercentage);
    }

    public void setPercentage(String propertyId, int percentage) {
        if (percentage < 0 || percentage > 100) {
            throw new IllegalArgumentException(
                    "Overbooking percentage must be between 0 and 100, got " + percentage);
        }
        overrides.put(propertyId, percentage);
    }
}
