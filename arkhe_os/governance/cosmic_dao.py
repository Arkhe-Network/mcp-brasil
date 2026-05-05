#!/usr/bin/env python3
"""
cosmic_dao.py — Framework de Governança Descentralizada (DAO Cósmica)
Permite a proposição, votação e execução autônoma de mudanças no ARKHE OS.
"""

import asyncio
import time
import hashlib
import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum, auto
import logging

from arkhe_os.consensus.federated_consensus_orchestrator import FederatedConsensusOrchestrator

class ProposalStatus(Enum):
    """Status possíveis de uma proposta na DAO Cósmica."""
    DRAFT = auto()
    ACTIVE = auto()
    PASSED = auto()
    REJECTED = auto()
    EXECUTED = auto()
    FAILED = auto()

@dataclass
class DAOProposal:
    """Proposta submetida à DAO Cósmica para votação e execução."""
    proposal_id: str
    proposer_id: str
    title: str
    description: str
    action_type: str  # e.g., 'parameter_tuning', 'topological_update', 'resource_allocation'
    action_payload: Dict[str, Any]
    timestamp: float
    status: ProposalStatus = ProposalStatus.DRAFT
    votes: Dict[str, bool] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'proposal_id': self.proposal_id,
            'proposer_id': self.proposer_id,
            'title': self.title,
            'description': self.description,
            'action_type': self.action_type,
            'action_payload': self.action_payload,
            'timestamp': self.timestamp,
            'status': self.status.name,
            'votes': self.votes,
            'metadata': self.metadata
        }

class CosmicDAO:
    """
    Sistema de Governança Descentralizada (DAO Cósmica) para decisões coletivas
    sobre a evolução do ARKHE OS.
    """
    def __init__(self, node_id: str, consensus_orchestrator: FederatedConsensusOrchestrator):
        self.node_id = node_id
        self.consensus_orchestrator = consensus_orchestrator
        self.proposals: Dict[str, DAOProposal] = {}

        logging.info(f"🏛️ CosmicDAO initialized for node {node_id}")

    def submit_proposal(self, title: str, description: str, action_type: str, action_payload: Dict[str, Any]) -> DAOProposal:
        """Submete uma nova proposta à DAO Cósmica e a ativa para votação."""
        proposal_id = hashlib.sha256(
            f"{self.node_id}:{title}:{time.time()}".encode()
        ).hexdigest()[:16]

        proposal = DAOProposal(
            proposal_id=proposal_id,
            proposer_id=self.node_id,
            title=title,
            description=description,
            action_type=action_type,
            action_payload=action_payload,
            timestamp=time.time(),
            status=ProposalStatus.ACTIVE
        )

        self.proposals[proposal_id] = proposal
        logging.info(f"📝 Proposal {proposal_id} submitted by {self.node_id}: {title}")
        return proposal

    async def cast_vote(self, proposal_id: str, vote: bool) -> bool:
        """Registra um voto para uma proposta ativa."""
        proposal = self.proposals.get(proposal_id)

        if not proposal:
            logging.error(f"❌ Proposal {proposal_id} not found.")
            return False

        if proposal.status != ProposalStatus.ACTIVE:
            logging.error(f"❌ Proposal {proposal_id} is not active. Status: {proposal.status.name}")
            return False

        proposal.votes[self.node_id] = vote
        logging.info(f"🗳️ Node {self.node_id} voted {'YES' if vote else 'NO'} on proposal {proposal_id}")

        # Simple majority evaluation for demonstration purposes
        await self._evaluate_proposal(proposal)

        return True

    async def _evaluate_proposal(self, proposal: DAOProposal):
        """Avalia se a proposta alcançou quórum/maioria para aprovação ou rejeição."""
        # For simplicity, evaluate whenever 2 votes are cast
        if len(proposal.votes) >= 2:
            yes_votes = sum(1 for v in proposal.votes.values() if v)
            no_votes = len(proposal.votes) - yes_votes

            if yes_votes > no_votes:
                proposal.status = ProposalStatus.PASSED
                logging.info(f"✅ Proposal {proposal.proposal_id} PASSED.")
            else:
                proposal.status = ProposalStatus.REJECTED
                logging.info(f"❌ Proposal {proposal.proposal_id} REJECTED.")

    async def execute_proposal(self, proposal_id: str) -> bool:
        """Executa uma proposta aprovada via consenso federado usando o Orchestrator."""
        proposal = self.proposals.get(proposal_id)

        if not proposal:
            logging.error(f"❌ Proposal {proposal_id} not found.")
            return False

        if proposal.status != ProposalStatus.PASSED:
            logging.error(f"❌ Cannot execute proposal {proposal_id} with status {proposal.status.name}.")
            return False

        logging.info(f"🚀 Submitting proposal {proposal_id} to Federated Consensus for execution...")

        # Format the proposal as a cosmic decision to be agreed upon by the federation
        decision = await self.consensus_orchestrator.propose_cosmic_decision(
            decision_type=proposal.action_type,
            metric_names=['cosmic.phi_c_global', 'operations.response_time_p99'], # Example metrics
            proposed_action=proposal.action_payload,
            priority=1.0
        )

        if decision and decision.get('success'):
            proposal.status = ProposalStatus.EXECUTED
            logging.info(f"✅ Proposal {proposal_id} EXECUTED successfully via consensus.")
            return True
        else:
            proposal.status = ProposalStatus.FAILED
            logging.error(f"❌ Proposal {proposal_id} execution FAILED during consensus.")
            return False

    def get_proposal(self, proposal_id: str) -> Optional[DAOProposal]:
        """Recupera uma proposta pelo seu ID."""
        return self.proposals.get(proposal_id)
