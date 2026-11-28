package com.saadshafi.enterpriseai.agentteam.adapter.in.web;

import com.saadshafi.enterpriseai.agentteam.domain.approval.ApprovalPolicy;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.time.Instant;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/approvals")
public class ApprovalController {

    private static final Logger AUDIT = LoggerFactory.getLogger("AUDIT");
    private final ApprovalPolicy policy = new ApprovalPolicy();

    @PostMapping
    public ApprovalPolicy.Decision approve(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody ApproveRequest body) {
        List<String> roles = jwt.getClaimAsStringList("roles");
        Set<String> roleSet = roles == null ? Set.of() : new HashSet<>(roles);
        ApprovalPolicy.Decision decision = policy.approve(body.deliveryId(), body.gate(), body.requester(),
                jwt.getSubject(), roleSet, Instant.now());
        AUDIT.info("agent_gate_approved delivery={} gate={} approver={}", decision.deliveryId(), decision.gate(),
                decision.approver());
        return decision;
    }

    @ExceptionHandler(IllegalStateException.class)
    @ResponseStatus(HttpStatus.FORBIDDEN)
    public String forbidden(IllegalStateException ex) {
        return ex.getMessage();
    }

    public record ApproveRequest(@NotBlank String deliveryId, @NotNull ApprovalPolicy.Gate gate,
            @NotBlank String requester) {
    }
}
