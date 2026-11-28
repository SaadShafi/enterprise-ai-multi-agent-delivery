package com.saadshafi.enterpriseai.agentteam.domain.port.out;

import com.saadshafi.enterpriseai.agentteam.domain.model.Prediction;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(DeliveryRequest request);
}
