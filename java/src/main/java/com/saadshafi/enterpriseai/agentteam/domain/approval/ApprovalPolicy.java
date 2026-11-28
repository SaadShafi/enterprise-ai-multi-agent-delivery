package com.saadshafi.enterpriseai.agentteam.domain.approval;

import java.time.Instant;
import java.util.Map;
import java.util.Set;

/** Separation of duties for agent approval gates. */
public final class ApprovalPolicy {

    public enum Gate { SPEC, RELEASE }

    public record Decision(String deliveryId, Gate gate, String approver, Instant at) {
    }

    private static final Map<Gate, String> REQUIRED_ROLE = Map.of(
            Gate.SPEC, "PRODUCT_OWNER",
            Gate.RELEASE, "TECH_LEAD");

    public Decision approve(String deliveryId, Gate gate, String requester, String approver, Set<String> approverRoles,
            Instant now) {
        if (deliveryId == null || !deliveryId.matches("[a-z0-9]{6,32}")) {
            throw new IllegalArgumentException("invalid delivery id");
        }
        if (approver.equals(requester)) {
            throw new IllegalStateException("requester cannot approve their own delivery");
        }
        String needed = REQUIRED_ROLE.get(gate);
        if (approverRoles == null || !approverRoles.contains(needed)) {
            throw new IllegalStateException("gate " + gate + " requires role " + needed);
        }
        return new Decision(deliveryId, gate, approver, now);
    }
}
