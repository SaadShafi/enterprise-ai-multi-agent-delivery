package com.saadshafi.enterpriseai.agentteam.domain.port.in;

import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryRequest;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeDeliveryUseCase {

    DeliveryResult analyze(DeliveryRequest request);
}
