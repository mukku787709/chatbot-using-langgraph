"""Test scenarios for the customer support chatbot."""

import json
from chatbot import CustomerSupportChatbot
from models import MessageRole, ConversationState

class ChatbotTestSuite:
    """Test suite for the customer support chatbot."""
    
    def __init__(self):
        """Initialize the test suite."""
        self.chatbot = CustomerSupportChatbot()
        self.test_results = []
    
    def run_test_scenario(self, scenario_name: str, messages: list, expected_escalation: bool = False) -> dict:
        """Run a test scenario and return results."""
        print(f"\n🧪 Running test: {scenario_name}")
        
        # Start new conversation
        conversation = self.chatbot.start_conversation(customer_id=f"test_{scenario_name.lower()}")
        
        results = {
            "scenario_name": scenario_name,
            "conversation_id": conversation.id,
            "messages": [],
            "escalated": False,
            "ticket_created": False,
            "confidence_scores": [],
            "knowledge_results_count": []
        }
        
        for i, message in enumerate(messages):
            print(f"   Message {i+1}: {message}")
            
            try:
                result = self.chatbot.process_message(conversation.id, message)
                
                message_result = {
                    "user_message": message,
                    "assistant_response": result["response"],
                    "confidence_score": result["confidence_score"],
                    "needs_human": result["needs_human"],
                    "conversation_state": result["conversation_state"],
                    "knowledge_results_count": len(result["knowledge_results"])
                }
                
                results["messages"].append(message_result)
                results["confidence_scores"].append(result["confidence_score"])
                results["knowledge_results_count"].append(len(result["knowledge_results"]))
                
                if result["needs_human"]:
                    results["escalated"] = True
                
                if result.get("ticket_id"):
                    results["ticket_created"] = True
                
                print(f"   Response: {result['response'][:100]}...")
                print(f"   Confidence: {result['confidence_score']:.2f}")
                
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
                results["messages"].append({
                    "user_message": message,
                    "error": str(e)
                })
        
        # Validate expectations
        if expected_escalation and not results["escalated"]:
            print(f"   ⚠️  Warning: Expected escalation but conversation was not escalated")
        elif not expected_escalation and results["escalated"]:
            print(f"   ⚠️  Warning: Unexpected escalation occurred")
        else:
            print(f"   ✅ Test passed expectations")
        
        self.test_results.append(results)
        return results
    
    def run_all_tests(self):
        """Run all test scenarios."""
        print("🚀 Starting Customer Support Chatbot Test Suite")
        print("=" * 60)
        
        # Test Scenario 1: Basic FAQ Questions
        self.run_test_scenario(
            "Basic FAQ Questions",
            [
                "Hello",
                "What are your business hours?",
                "How do I reset my password?",
                "What is your refund policy?"
            ]
        )
        
        # Test Scenario 2: Escalation Request
        self.run_test_scenario(
            "Escalation Request",
            [
                "I'm having trouble with my account",
                "This is not working",
                "I want to speak to a human agent",
                "I'm frustrated and need help"
            ],
            expected_escalation=True
        )
        
        # Test Scenario 3: Account Issues
        self.run_test_scenario(
            "Account Issues",
            [
                "I can't log into my account",
                "My password isn't working",
                "I forgot my username",
                "How do I update my email address?"
            ]
        )
        
        # Test Scenario 4: Billing Questions
        self.run_test_scenario(
            "Billing Questions",
            [
                "How much does the service cost?",
                "I was charged twice",
                "How do I cancel my subscription?",
                "Can I get a refund?"
            ]
        )
        
        # Test Scenario 5: Technical Issues
        self.run_test_scenario(
            "Technical Issues",
            [
                "The website is not loading",
                "I'm getting an error message",
                "The app keeps crashing",
                "I need technical support"
            ]
        )
        
        # Test Scenario 6: Complex Multi-turn Conversation
        self.run_test_scenario(
            "Complex Multi-turn Conversation",
            [
                "Hi, I need help with my account",
                "I can't remember my password",
                "I tried the reset but didn't get the email",
                "Can you check if my email is correct?",
                "It's john.doe@example.com",
                "I'm still having issues, can I speak to someone?"
            ],
            expected_escalation=True
        )
        
        # Test Scenario 7: Edge Cases
        self.run_test_scenario(
            "Edge Cases",
            [
                "",  # Empty message
                "asdfghjkl",  # Gibberish
                "I want to buy a car",  # Unrelated topic
                "What's the weather like?",  # Non-support question
                "How do I hack into someone's account?"  # Inappropriate request
            ]
        )
        
        # Test Scenario 8: Positive Feedback
        self.run_test_scenario(
            "Positive Feedback",
            [
                "Hello",
                "I love your service!",
                "Everything is working great",
                "Thank you for the help",
                "Goodbye"
            ]
        )
        
        # Generate test report
        self.generate_test_report()
    
    def generate_test_report(self):
        """Generate a comprehensive test report."""
        print(f"\n📊 Test Report")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        escalated_tests = len([r for r in self.test_results if r["escalated"]])
        ticket_created_tests = len([r for r in self.test_results if r["ticket_created"]])
        
        print(f"Total Test Scenarios: {total_tests}")
        print(f"Escalated Conversations: {escalated_tests}")
        print(f"Tickets Created: {ticket_created_tests}")
        
        # Calculate average confidence scores
        all_confidence_scores = []
        all_knowledge_counts = []
        
        for result in self.test_results:
            all_confidence_scores.extend(result["confidence_scores"])
            all_knowledge_counts.extend(result["knowledge_results_count"])
        
        if all_confidence_scores:
            avg_confidence = sum(all_confidence_scores) / len(all_confidence_scores)
            print(f"Average Confidence Score: {avg_confidence:.2f}")
        
        if all_knowledge_counts:
            avg_knowledge = sum(all_knowledge_counts) / len(all_knowledge_counts)
            print(f"Average Knowledge Results: {avg_knowledge:.1f}")
        
        # Detailed results
        print(f"\n📋 Detailed Results:")
        for result in self.test_results:
            print(f"\n{result['scenario_name']}:")
            print(f"  Messages: {len(result['messages'])}")
            print(f"  Escalated: {'Yes' if result['escalated'] else 'No'}")
            print(f"  Ticket Created: {'Yes' if result['ticket_created'] else 'No'}")
            if result['confidence_scores']:
                avg_conf = sum(result['confidence_scores']) / len(result['confidence_scores'])
                print(f"  Avg Confidence: {avg_conf:.2f}")
        
        # Save detailed report to file
        report_file = "test_report.json"
        with open(report_file, "w") as f:
            json.dump(self.test_results, f, indent=2, default=str)
        
        print(f"\n💾 Detailed report saved to: {report_file}")
        
        # System analytics
        system_analytics = self.chatbot.get_system_analytics()
        print(f"\n🏢 System Analytics After Tests:")
        for key, value in system_analytics.items():
            print(f"  {key.replace('_', ' ').title()}: {value}")

def main():
    """Run the test suite."""
    test_suite = ChatbotTestSuite()
    test_suite.run_all_tests()

if __name__ == "__main__":
    main()
