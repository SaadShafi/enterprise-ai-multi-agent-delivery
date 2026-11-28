package com.saadshafi.enterpriseai.agentteam.domain.port.out;

import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryRequest;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(DeliveryRequest request, DeliveryResult result);
}
