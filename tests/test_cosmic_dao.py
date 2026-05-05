import unittest
import asyncio
import time
from unittest.mock import MagicMock, AsyncMock

from arkhe_os.governance.cosmic_dao import CosmicDAO, DAOProposal, ProposalStatus
from arkhe_os.consensus.federated_consensus_orchestrator import FederatedConsensusOrchestrator

class TestCosmicDAO(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Mock the consensus orchestrator
        self.mock_orchestrator = MagicMock(spec=FederatedConsensusOrchestrator)
        # Mock its propose_cosmic_decision async method
        self.mock_orchestrator.propose_cosmic_decision = AsyncMock(return_value={'success': True, 'decision_id': 'mocked_id'})

        self.dao = CosmicDAO(node_id="node_test_1", consensus_orchestrator=self.mock_orchestrator)

    def test_submit_proposal(self):
        proposal = self.dao.submit_proposal(
            title="Increase Quantum Allocation",
            description="Boost quantum compute capacity by 20%",
            action_type="resource_allocation",
            action_payload={"quantum_compute": "+20%"}
        )

        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.title, "Increase Quantum Allocation")
        self.assertEqual(proposal.proposer_id, "node_test_1")
        self.assertEqual(proposal.status, ProposalStatus.ACTIVE)
        self.assertIn(proposal.proposal_id, self.dao.proposals)

    async def test_cast_vote_passed(self):
        proposal = self.dao.submit_proposal(
            title="Test Vote",
            description="Test vote mechanics",
            action_type="parameter_tuning",
            action_payload={"param": 1}
        )

        # Cast first vote
        await self.dao.cast_vote(proposal.proposal_id, True)
        self.assertEqual(proposal.status, ProposalStatus.ACTIVE)

        # Cast second vote to reach simple majority
        # Temporarily mock a second node voting
        original_node_id = self.dao.node_id
        self.dao.node_id = "node_test_2"
        await self.dao.cast_vote(proposal.proposal_id, True)
        self.dao.node_id = original_node_id

        self.assertEqual(proposal.status, ProposalStatus.PASSED)

    async def test_cast_vote_rejected(self):
        proposal = self.dao.submit_proposal(
            title="Test Reject Vote",
            description="Test vote mechanics rejecting",
            action_type="parameter_tuning",
            action_payload={"param": 1}
        )

        # Cast first NO vote
        await self.dao.cast_vote(proposal.proposal_id, False)
        self.assertEqual(proposal.status, ProposalStatus.ACTIVE)

        # Cast second NO vote to reach simple majority
        original_node_id = self.dao.node_id
        self.dao.node_id = "node_test_2"
        await self.dao.cast_vote(proposal.proposal_id, False)
        self.dao.node_id = original_node_id

        self.assertEqual(proposal.status, ProposalStatus.REJECTED)

    async def test_execute_proposal_success(self):
        proposal = self.dao.submit_proposal(
            title="Execute me",
            description="To be executed",
            action_type="resource_allocation",
            action_payload={"some_res": 42}
        )

        proposal.status = ProposalStatus.PASSED

        result = await self.dao.execute_proposal(proposal.proposal_id)

        self.assertTrue(result)
        self.assertEqual(proposal.status, ProposalStatus.EXECUTED)
        self.mock_orchestrator.propose_cosmic_decision.assert_called_once()

    async def test_execute_proposal_fail_unpassed(self):
        proposal = self.dao.submit_proposal(
            title="Execute me unpassed",
            description="To be rejected execution",
            action_type="resource_allocation",
            action_payload={"some_res": 42}
        )

        result = await self.dao.execute_proposal(proposal.proposal_id)

        self.assertFalse(result)
        self.assertEqual(proposal.status, ProposalStatus.ACTIVE)
        self.mock_orchestrator.propose_cosmic_decision.assert_not_called()

if __name__ == '__main__':
    unittest.main()
