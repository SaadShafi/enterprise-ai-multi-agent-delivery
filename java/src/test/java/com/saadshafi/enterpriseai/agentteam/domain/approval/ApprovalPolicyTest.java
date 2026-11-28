package com.saadshafi.enterpriseai.agentteam.domain.approval;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.time.Instant;
import java.util.Set;
import org.junit.jupiter.api.Test;

class ApprovalPolicyTest {

    private final ApprovalPolicy policy = new ApprovalPolicy();
    private final Instant now = Instant.parse("2026-01-15T10:00:00Z");

    @Test
    void productOwnerApprovesSpec() {
        var d = policy.approve("abc123def456", ApprovalPolicy.Gate.SPEC, "dev", "po", Set.of("PRODUCT_OWNER"), now);
        assertThat(d.approver()).isEqualTo("po");
    }

    @Test
    void enforcesSeparationOfDutiesAndRoles() {
        assertThatThrownBy(() -> policy.approve("abc123def456", ApprovalPolicy.Gate.SPEC, "dev", "dev",
                Set.of("PRODUCT_OWNER"), now)).isInstanceOf(IllegalStateException.class);
        assertThatThrownBy(() -> policy.approve("abc123def456", ApprovalPolicy.Gate.RELEASE, "dev", "po",
                Set.of("PRODUCT_OWNER"), now)).hasMessageContaining("TECH_LEAD");
        assertThatThrownBy(() -> policy.approve("../etc", ApprovalPolicy.Gate.SPEC, "dev", "po",
                Set.of("PRODUCT_OWNER"), now)).isInstanceOf(IllegalArgumentException.class);
    }
}
