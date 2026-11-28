package com.saadshafi.enterpriseai.agentteam.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record DeliveryResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public DeliveryResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
