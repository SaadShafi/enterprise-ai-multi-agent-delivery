package com.saadshafi.enterpriseai.agentteam.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.agentteam.domain.model.Prediction;
import com.saadshafi.enterpriseai.agentteam.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryRequest;
import com.saadshafi.enterpriseai.agentteam.domain.model.DeliveryResult;
import com.saadshafi.enterpriseai.agentteam.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class DeliveryServiceTest {

    private final List<DeliveryResult> audited = new ArrayList<>();

    private DeliveryService serviceReturning(double score) {
        return new DeliveryService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        DeliveryResult result = serviceReturning(0.93).analyze(new DeliveryRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        DeliveryResult result = serviceReturning(0.1).analyze(new DeliveryRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
