"""
Comprehensive test suite for the Agentic RAG API server.
Tests cover setup, API endpoints, agent behavior, and error handling.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server import AgenticRAGAPI


class TestAgenticRAGAPI:
    """Test suite for the AgenticRAGAPI class."""
    
    @pytest.fixture
    def api_instance(self):
        """Create an API instance for testing."""
        return AgenticRAGAPI()
    
    def test_api_initialization(self, api_instance):
        """Test that the API can be initialized."""
        assert api_instance is not None
        assert isinstance(api_instance, AgenticRAGAPI)
    
    @patch('server.Agent')
    @patch('server.Task')
    @patch('server.Crew')
    @patch('server.SerperDevTool')
    def test_setup(self, mock_serper, mock_crew, mock_task, mock_agent, api_instance):
        """Test the setup method creates agents, tasks, and crew."""
        # Mock the agents
        mock_researcher = MagicMock()
        mock_writer = MagicMock()
        mock_agent.side_effect = [mock_researcher, mock_writer]
        
        # Mock the tasks
        mock_researcher_task = MagicMock()
        mock_writer_task = MagicMock()
        mock_task.side_effect = [mock_researcher_task, mock_writer_task]
        
        # Mock the crew
        mock_crew_instance = MagicMock()
        mock_crew.return_value = mock_crew_instance
        
        # Run setup
        api_instance.setup(device=None)
        
        # Verify agents were created
        assert mock_agent.call_count == 2
        
        # Verify tasks were created
        assert mock_task.call_count == 2
        
        # Verify crew was created
        mock_crew.assert_called_once()
        assert api_instance.crew == mock_crew_instance
    
    def test_decode_request(self, api_instance):
        """Test request decoding."""
        request = {"query": "What is AI?"}
        result = api_instance.decode_request(request)
        assert result == "What is AI?"
    
    def test_decode_request_missing_query(self, api_instance):
        """Test request decoding with missing query."""
        request = {}
        with pytest.raises(KeyError):
            api_instance.decode_request(request)
    
    @patch('server.Agent')
    @patch('server.Task')
    @patch('server.Crew')
    @patch('server.SerperDevTool')
    def test_predict(self, mock_serper, mock_crew, mock_task, mock_agent, api_instance):
        """Test the predict method."""
        # Setup the API
        mock_crew_instance = MagicMock()
        mock_crew_instance.kickoff.return_value = "AI is artificial intelligence."
        mock_crew.return_value = mock_crew_instance
        
        api_instance.setup(device=None)
        
        # Test prediction
        query = "What is AI?"
        result = api_instance.predict(query)
        
        # Verify crew.kickoff was called with correct inputs
        mock_crew_instance.kickoff.assert_called_once_with(inputs={"query": query})
        assert result == "AI is artificial intelligence."
    
    def test_encode_response(self, api_instance):
        """Test response encoding."""
        output = "This is a test response."
        result = api_instance.encode_response(output)
        assert result == {"output": output}
        assert isinstance(result, dict)
    
    @patch('server.Agent')
    @patch('server.Task')
    @patch('server.Crew')
    @patch('server.SerperDevTool')
    def test_full_workflow(self, mock_serper, mock_crew, mock_task, mock_agent, api_instance):
        """Test the complete workflow from request to response."""
        # Setup mocks
        mock_crew_instance = MagicMock()
        mock_crew_instance.kickoff.return_value = "Complete response"
        mock_crew.return_value = mock_crew_instance
        
        # Setup API
        api_instance.setup(device=None)
        
        # Simulate full workflow
        request = {"query": "Test query"}
        query = api_instance.decode_request(request)
        prediction = api_instance.predict(query)
        response = api_instance.encode_response(prediction)
        
        # Verify
        assert query == "Test query"
        assert prediction == "Complete response"
        assert response == {"output": "Complete response"}


class TestIntegration:
    """Integration tests for the complete system."""
    
    @patch('server.Agent')
    @patch('server.Task')
    @patch('server.Crew')
    @patch('server.SerperDevTool')
    def test_end_to_end_flow(self, mock_serper, mock_crew, mock_task, mock_agent):
        """Test end-to-end flow with realistic data."""
        # Create realistic mock responses
        mock_crew_instance = MagicMock()
        mock_crew_instance.kickoff.return_value = MagicMock(
            raw="Artificial Intelligence (AI) is the simulation of human intelligence processes by machines."
        )
        mock_crew.return_value = mock_crew_instance
        
        # Create and setup API
        api = AgenticRAGAPI()
        api.setup(device=None)
        
        # Simulate request
        request = {"query": "What is artificial intelligence?"}
        query = api.decode_request(request)
        result = api.predict(query)
        response = api.encode_response(result)
        
        # Verify the flow
        assert "query" in request
        assert query == request["query"]
        assert "output" in response


class TestErrorHandling:
    """Test error handling scenarios."""
    
    @pytest.fixture
    def api_instance(self):
        """Create an API instance for testing."""
        return AgenticRAGAPI()
    
    def test_invalid_request_format(self, api_instance):
        """Test handling of invalid request format."""
        invalid_requests = [
            None,
            "",
            [],
            {"wrong_key": "value"}
        ]
        
        for req in invalid_requests:
            with pytest.raises((KeyError, TypeError, AttributeError)):
                api_instance.decode_request(req)
    
    def test_empty_query(self, api_instance):
        """Test handling of empty query."""
        request = {"query": ""}
        result = api_instance.decode_request(request)
        assert result == ""


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
