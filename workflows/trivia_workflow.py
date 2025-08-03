from agents.game_master import game_master
from agents.web_fetcher import web_fetcher
from agents.sql_agent import sql_agent
from teams.answer_handlers import answer_team
from teams.question_builders import question_team
from agno.workflow import Workflow, RunResponse, RunEvent
from typing import Iterator
import pprint


class TriviaWorkflow(Workflow):
    description = "Trivia game orchestrating solo agents and teams"

    game_master = game_master
    web_fetcher = web_fetcher
    sql_agent = sql_agent
    question_team = question_team
    answer_team = answer_team

    def run(self) -> Iterator[RunResponse]:
        # Game state
        wrong_attempts = 0
        max_wrong_attempts = 3
        game_active = True

        yield RunResponse(
            events=RunEvent.workflow_started,
            content="🎯 Welcome to the Trivia Game! Let's start...\n",
        )

        # Step 1: Game Master picks a random topic
        yield RunResponse(
            events=RunEvent.workflow_started,
            content="🎲 Game Master is selecting a random topic...",
        )

        topic_response = self.game_master.run(
            "Respond with just the topic name and briefly explain what type of question should be generated."
        )

        yield RunResponse(
            events=RunEvent.workflow_started,
            content=f"📋 Topic selected: {topic_response.content}",
        )

        # Step 2: Fetch data based on topic
        topic_lower = topic_response.content.lower()
        print("=" * 50)
        pprint.pprint(topic_lower)
        print("=" * 50)
        if "trending" in topic_lower or "news" in topic_lower:
            yield RunResponse(
                events=RunEvent.workflow_started,
                content="🌐 Fetching trending news data...",
            )

            data_response = self.web_fetcher.run(
                f"Search for recent trending news or current events. "
                f"Find interesting facts that could be turned into trivia questions. "
                f"Focus on: {topic_response.content}"
            )

        elif "country" in topic_lower:
            yield RunResponse(
                events=RunEvent.workflow_started,
                content="🗄️ Querying country database...",
            )

            data_response = self.sql_agent.run(
                "Get a random country fact from the world_factbook database."
                "Include interesting details about geography, population, economy, or culture."
            )

        else:  # movies, sports, or other topics
            yield RunResponse(
                events=RunEvent.workflow_started,
                content=f"🔍 Searching for {topic_response.content} information...",
            )

            data_response = self.web_fetcher.run(
                f"Search for interesting facts about {topic_response.content}. "
                f"Find recent information that would make good trivia questions."
            )

        yield RunResponse(
            events=RunEvent.workflow_started,
            content=f"📊 Data collected: {data_response.content[:200]}...",
        )

        # Step 3: Question team builds the question
        yield RunResponse(
            events=RunEvent.workflow_started,
            content="❓ Question building team is creating your trivia question...",
        )

        question_response = self.question_team.run(
            f"Based on this information: {data_response.content}\n\n"
            f"Create a multiple-choice trivia question with:\n"
            f"1. A clear, engaging question\n"
            f"2. Four answer options (A, B, C, D)\n"
            f"3. Indicate which option is correct\n"
            f"4. Make it challenging but fair\n"
            f"Topic category: {topic_response.content}"
        )

        yield RunResponse(
            events=RunEvent.workflow_started,
            content=f"✅ Question ready!\n\n{question_response.content}",
        )

        # Extract the correct answer from the question response
        correct_answer = self._extract_correct_answer(question_response.content)

        # Step 4: Game loop - handle user answers
        while game_active and wrong_attempts < max_wrong_attempts:
            yield RunResponse(
                events=RunEvent.workflow_started,
                content="\n🤔 What's your answer? (Enter A, B, C, or D)",
            )

            # Get user input - this is where the fix is needed
            user_answer = input("Your answer (A/B/C/D): ").strip().upper()

            print("=" * 50)
            print(f"User answered: {user_answer}")
            print("=" * 50)

            # Step 5: Validate the answer
            yield RunResponse(
                events=RunEvent.workflow_started, content="🔍 Checking your answer..."
            )

            validation_response = self.answer_team.run(
                f"User answered: {user_answer}\n"
                f"Correct answer: {correct_answer}\n"
                f"Original question: {question_response.content}\n"
                f"Wrong attempts so far: {wrong_attempts}\n\n"
                f"Tasks:\n"
                f"1. Check if the answer is correct (handle variations like 'a', 'A', 'option a', etc.)\n"
                f"2. If correct: congratulate and end game\n"
                f"3. If wrong: provide a helpful hint without giving away the answer\n"
                f"4. Be encouraging and educational"
            )

            yield RunResponse(
                events=RunEvent.workflow_started, content=validation_response.content
            )

            # Check if answer was correct
            if self._is_correct_answer(
                user_answer, correct_answer, validation_response.content
            ):
                yield RunResponse(
                    events=RunEvent.workflow_completed,
                    content="🎉 Congratulations! You got it right! Game completed successfully!",
                )
                game_active = False
                break
            else:
                wrong_attempts += 1
                remaining_attempts = max_wrong_attempts - wrong_attempts

                if remaining_attempts > 0:
                    yield RunResponse(
                        events=RunEvent.workflow_started,
                        content=f"❌ That's not correct. You have {remaining_attempts} attempts remaining.\n",
                    )

                    # Provide additional hint with web search if needed
                    if remaining_attempts <= 1:  # Last attempt, give extra help
                        yield RunResponse(
                            events=RunEvent.workflow_started,
                            content="🔍 Getting additional information to help you...",
                        )

                        hint_response = self.web_fetcher.run(
                            f"Search for more context about: {topic_response.content}\n"
                            f"Question context: {question_response.content}\n"
                            f"Provide educational context that could help answer the question "
                            f"without directly giving away the answer."
                        )

                        yield RunResponse(
                            events=RunEvent.workflow_started,
                            content=f"💡 Additional context: {hint_response.content}",
                        )
                else:
                    yield RunResponse(
                        events=RunEvent.workflow_completed,
                        content=f"💔 Game Over! You've used all {max_wrong_attempts} attempts.\n"
                        f"The correct answer was: {correct_answer}\n"
                        f"Thanks for playing! Better luck next time! 🎮",
                    )
                    game_active = False

    def _extract_correct_answer(self, question_content: str) -> str:
        """Extract the correct answer from the question team response"""
        lines = question_content.lower().split("\n")
        for line in lines:
            if "correct" in line and ("answer" in line or "option" in line):
                # Try to extract the letter (A, B, C, D)
                for char in line.upper():
                    if char in ["A", "B", "C", "D"]:
                        return char
        return "A"  # Default fallback

    def _is_correct_answer(
        self, user_answer: str, correct_answer: str, validation_content: str
    ) -> bool:
        """Determine if the user's answer is correct"""
        # First check for explicit incorrect indicators
        validation_lower = validation_content.lower()
        incorrect_indicators = [
            "incorrect",
            "wrong",
            "not correct",
            "not right",
            "try again",
            "that's not",
        ]

        # If validation explicitly says it's wrong, return False
        if any(indicator in validation_lower for indicator in incorrect_indicators):
            return False

        # Check validation content for success indicators (only if no incorrect indicators)
        success_indicators = [
            "congratulations",
            "well done",
            "excellent",
            "perfect",
            "you got it right",
            "that's right",
            "correct answer",
        ]

        # Look for positive confirmation patterns
        for indicator in success_indicators:
            if indicator in validation_lower:
                return True

        # Direct comparison as fallback
        if user_answer and correct_answer:
            user_clean = user_answer.strip().upper()
            correct_clean = correct_answer.strip().upper()
            return (
                user_clean == correct_clean or user_clean == f"OPTION {correct_clean}"
            )

        return False


# Usage example
if __name__ == "__main__":
    workflow = TriviaWorkflow()

    print("Starting Trivia Game Workflow...")
    for response in workflow.run():
        print(f"[{response.events.value}] {response.content}")
