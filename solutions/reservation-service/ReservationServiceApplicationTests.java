// REFERENCE IMPLEMENTATION ONLY -- pre-lab setup section 3 (the 20%
// overbooking feature). REPLACES the existing file at
// src/test/java/com/breezewood/reservation/ReservationServiceApplicationTests.java
// only if you didn't finish building this feature in the pre-lab exercise;
// see Section 1's Readiness check for the full catch-up procedure.
//
// Adds allowance-aware assertions on top of the starter's contextLoads()
// check, with InventoryClient replaced by a Mockito double so no running
// inventory-service is needed to run this test.
package com.breezewood.reservation;

import com.breezewood.reservation.client.InventoryClient;
import com.breezewood.reservation.model.InventoryRecord;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class ReservationServiceApplicationTests {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private InventoryClient inventoryClient;

    @BeforeEach
    void stubDefaultInventory() {
        when(inventoryClient.getInventory("BLR-001", "DELUXE"))
                .thenReturn(new InventoryRecord("BLR-001", "DELUXE", 10, 0));
    }

    @Test
    void contextLoads() {
        // Confirms the Spring context wires up (controller -> service -> client)
        // before you start layering the agent on top in Section 2.
    }

    @Test
    void capacityEndpointAppliesTheDefault20PercentAllowance() throws Exception {
        // spec.md's user scenario: 10 published, 20% allowance -> capacity 12.
        mockMvc.perform(get("/api/properties/BLR-001/rooms/DELUXE/capacity"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.publishedRooms").value(10))
                .andExpect(jsonPath("$.percentage").value(20))
                .andExpect(jsonPath("$.capacity").value(12))
                .andExpect(jsonPath("$.available").value(12));
    }

    @Test
    void bookingBeyondTheAllowanceIsRejectedWith409() throws Exception {
        when(inventoryClient.getInventory("BLR-001", "DELUXE"))
                .thenReturn(new InventoryRecord("BLR-001", "DELUXE", 10, 11));

        mockMvc.perform(post("/api/reservations")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"propertyId":"BLR-001","roomType":"DELUXE","rooms":2,
                                 "guestName":"Asha Rao","guestEmail":"asha@example.com",
                                 "checkIn":"2026-01-10","checkOut":"2026-01-12"}"""))
                .andExpect(status().isConflict());
    }
}
