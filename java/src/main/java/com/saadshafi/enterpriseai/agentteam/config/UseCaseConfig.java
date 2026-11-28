package com.saadshafi.enterpriseai.agentteam.config;

import com.saadshafi.enterpriseai.agentteam.application.DeliveryService;
import com.saadshafi.enterpriseai.agentteam.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.agentteam.domain.port.in.AnalyzeDeliveryUseCase;
import com.saadshafi.enterpriseai.agentteam.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.agentteam.domain.port.out.ModelInferencePort;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Composition root: wires framework-free use cases to their adapters. */
@Configuration
public class UseCaseConfig {

    @Bean
    RiskPolicy riskPolicy(
            @Value("${risk.medium-threshold:0.5}") double medium,
            @Value("${risk.high-threshold:0.8}") double high) {
        return new RiskPolicy(medium, high);
    }

    @Bean
    AnalyzeDeliveryUseCase analyzeDeliveryUseCase(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        return new DeliveryService(inference, audit, policy);
    }
}
