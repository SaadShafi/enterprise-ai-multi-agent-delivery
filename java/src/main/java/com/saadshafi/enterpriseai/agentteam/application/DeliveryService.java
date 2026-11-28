package com.saadshafi.enterpriseai.agentteam.application;

import com.saadshafi.enterpriseai.agentteam.domain.model.Prediction;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryRequest;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryResult;
import com.saadshafi.enterpriseai.agentteam.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.agentteam.domain.port.in.AnalyzeDeliveryUseCase;
import com.saadshafi.enterpriseai.agentteam.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.agentteam.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class DeliveryService implements AnalyzeDeliveryUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public DeliveryService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public DeliveryResult analyze(DeliveryRequest request) {
        Prediction prediction = inference.predict(request);
        DeliveryResult result = new DeliveryResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
