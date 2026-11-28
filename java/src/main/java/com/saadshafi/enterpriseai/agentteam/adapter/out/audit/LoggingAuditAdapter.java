package com.saadshafi.enterpriseai.agentteam.adapter.out.audit;

import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryRequest;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryResult;
import com.saadshafi.enterpriseai.agentteam.domain.port.out.AuditPort;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * Audit adapter writing structured log lines with masked identifiers.
 * Swap in an append-only event store (Event Sourcing + Outbox) for production audit trails.
 */
@Component
public class LoggingAuditAdapter implements AuditPort {

    private static final Logger AUDIT = LoggerFactory.getLogger("AUDIT");

    @Override
    public void record(DeliveryRequest request, DeliveryResult result) {
        AUDIT.info("decision subject={} riskLevel={} score={} model={}",
                mask(request.subjectId()), result.riskLevel(), result.score(), result.modelVersion());
    }

    static String mask(String id) {
        if (id.length() <= 4) {
            return "****";
        }
        return "*".repeat(id.length() - 4) + id.substring(id.length() - 4);
    }
}
