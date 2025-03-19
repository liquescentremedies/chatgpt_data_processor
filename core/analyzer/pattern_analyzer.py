"""
Pattern analyzer for detecting neurodivergent patterns in ChatGPT conversations.
Focuses on identifying patterns related to hyperfocus, executive function,
special interests, and other neurodivergent traits.
"""

import re
from typing import Dict, List, Any, Optional
import logging
from collections import defaultdict

from ..utils import setup_logging

class PatternAnalyzer:
    """Analyzes conversations for neurodivergent patterns and traits."""

    def __init__(self, log_level: int = logging.INFO):
        """
        Initialize the pattern analyzer.

        Args:
            log_level: Logging level (default: INFO)
        """
        self.logger = setup_logging()
        self.logger.setLevel(log_level)

        # Define pattern indicators
        self.patterns = {
            "hyperfocus": {
                "indicators": [
                    r"\b(detail|specific|precise|exactly|particular)\b",
                    r"\b(focus|concentrate|attention|absorbed)\b",
                    r"\b(hours|long time|extensively|deeply)\b"
                ],
                "context_window": 5  # Number of messages for context
            },
            "executive_function": {
                "indicators": [
                    r"\b(organize|plan|schedule|manage|prioritize)\b",
                    r"\b(forget|remember|remind|track|list)\b",
                    r"\b(overwhelm|difficult|challenge|struggle)\b"
                ],
                "context_window": 3
            },
            "special_interests": {
                "indicators": [
                    r"\b(fascinate|interest|passion|love|enjoy)\b",
                    r"\b(research|study|learn|explore|discover)\b",
                    r"\b(collection|series|category|topic)\b"
                ],
                "context_window": 4
            },
            "sensory_processing": {
                "indicators": [
                    r"\b(bright|loud|quiet|soft|intense)\b",
                    r"\b(feel|touch|sound|noise|light)\b",
                    r"\b(overwhelm|sensitive|react|response)\b"
                ],
                "context_window": 2
            },
            "social_interaction": {
                "indicators": [
                    r"\b(understand|interpret|mean|imply)\b",
                    r"\b(social|interact|communicate|express)\b",
                    r"\b(direct|literal|explicit|clear)\b"
                ],
                "context_window": 3
            }
        }

    def analyze_patterns(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze conversation for neurodivergent patterns.

        Args:
            conversation: Conversation data dictionary

        Returns:
            Dictionary containing detected patterns and their analysis
        """
        results = {
            "detected_patterns": {},
            "pattern_sequences": [],
            "overall_indicators": {},
            "recommendations": []
        }

        try:
            messages = conversation.get("messages", [])
            if not messages:
                return results

            # Analyze each pattern type
            for pattern_type, config in self.patterns.items():
                pattern_results = self._analyze_pattern(
                    messages,
                    config["indicators"],
                    config["context_window"]
                )
                results["detected_patterns"][pattern_type] = pattern_results

            # Analyze pattern sequences
            results["pattern_sequences"] = self._analyze_sequences(messages)

            # Calculate overall indicators
            results["overall_indicators"] = self._calculate_indicators(
                results["detected_patterns"]
            )

            # Generate recommendations
            results["recommendations"] = self._generate_recommendations(
                results["overall_indicators"]
            )

        except Exception as e:
            self.logger.error(f"Error analyzing patterns: {e}")

        return results

    def _analyze_pattern(
        self,
        messages: List[Dict[str, Any]],
        indicators: List[str],
        context_window: int
    ) -> Dict[str, Any]:
        """
        Analyze messages for a specific pattern type.

        Args:
            messages: List of conversation messages
            indicators: List of regex patterns to match
            context_window: Number of messages to include for context

        Returns:
            Dictionary containing pattern analysis
        """
        results = {
            "occurrences": [],
            "frequency": 0.0,
            "strength": 0.0,
            "context_examples": []
        }

        try:
            total_messages = len(messages)
            if total_messages == 0:
                return results

            # Compile regex patterns
            patterns = [re.compile(indicator, re.IGNORECASE) for indicator in indicators]

            # Analyze each message
            for i, message in enumerate(messages):
                text = message.get("text", "")
                if not text:
                    continue

                # Check for pattern matches
                matches = []
                for pattern in patterns:
                    matches.extend(pattern.finditer(text))

                if matches:
                    # Record occurrence
                    results["occurrences"].append({
                        "message_index": i,
                        "matches": [m.group() for m in matches]
                    })

                    # Get context messages
                    start_idx = max(0, i - context_window)
                    end_idx = min(total_messages, i + context_window + 1)
                    context = messages[start_idx:end_idx]

                    # Add context example
                    results["context_examples"].append({
                        "center_message": text,
                        "context": [m.get("text", "") for m in context],
                        "matches": [m.group() for m in matches]
                    })

            # Calculate metrics
            num_occurrences = len(results["occurrences"])
            results["frequency"] = num_occurrences / total_messages
            results["strength"] = min(1.0, num_occurrences / 10)  # Cap at 1.0

        except Exception as e:
            self.logger.error(f"Error in pattern analysis: {e}")

        return results

    def _analyze_sequences(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze sequences of patterns across messages.

        Args:
            messages: List of conversation messages

        Returns:
            List of detected pattern sequences
        """
        sequences = []
        try:
            # Track pattern occurrences over time
            timeline = []
            for i, message in enumerate(messages):
                text = message.get("text", "")
                if not text:
                    continue

                # Check each pattern type
                detected = []
                for pattern_type, config in self.patterns.items():
                    for indicator in config["indicators"]:
                        if re.search(indicator, text, re.IGNORECASE):
                            detected.append(pattern_type)
                            break

                if detected:
                    timeline.append({
                        "message_index": i,
                        "patterns": detected
                    })

            # Analyze timeline for sequences
            if len(timeline) >= 2:
                current_sequence = [timeline[0]]
                for entry in timeline[1:]:
                    # Check if this entry continues the sequence
                    prev = current_sequence[-1]
                    if (entry["message_index"] - prev["message_index"] <= 3 and
                            any(p in prev["patterns"] for p in entry["patterns"])):
                        current_sequence.append(entry)
                    else:
                        # Save sequence if long enough and start new one
                        if len(current_sequence) >= 3:
                            sequences.append({
                                "start_index": current_sequence[0]["message_index"],
                                "end_index": current_sequence[-1]["message_index"],
                                "patterns": list(set(
                                    p for entry in current_sequence
                                    for p in entry["patterns"]
                                )),
                                "length": len(current_sequence)
                            })
                        current_sequence = [entry]

                # Check final sequence
                if len(current_sequence) >= 3:
                    sequences.append({
                        "start_index": current_sequence[0]["message_index"],
                        "end_index": current_sequence[-1]["message_index"],
                        "patterns": list(set(
                            p for entry in current_sequence
                            for p in entry["patterns"]
                        )),
                        "length": len(current_sequence)
                    })

        except Exception as e:
            self.logger.error(f"Error analyzing sequences: {e}")

        return sequences

    def _calculate_indicators(self, pattern_results: Dict[str, Any]) -> Dict[str, float]:
        """
        Calculate overall indicators from pattern results.

        Args:
            pattern_results: Dictionary of pattern analysis results

        Returns:
            Dictionary of overall indicators
        """
        indicators = {}
        try:
            # Calculate composite scores for each aspect
            indicators["focus_intensity"] = pattern_results.get("hyperfocus", {}).get("strength", 0.0)
            indicators["executive_load"] = pattern_results.get("executive_function", {}).get("strength", 0.0)
            indicators["interest_depth"] = pattern_results.get("special_interests", {}).get("strength", 0.0)
            indicators["sensory_sensitivity"] = pattern_results.get("sensory_processing", {}).get("strength", 0.0)
            indicators["social_complexity"] = pattern_results.get("social_interaction", {}).get("strength", 0.0)

            # Calculate overall engagement score
            indicators["overall_engagement"] = sum(indicators.values()) / len(indicators)

        except Exception as e:
            self.logger.error(f"Error calculating indicators: {e}")

        return indicators

    def _generate_recommendations(self, indicators: Dict[str, float]) -> List[str]:
        """
        Generate recommendations based on pattern indicators.

        Args:
            indicators: Dictionary of pattern indicators

        Returns:
            List of recommendations
        """
        recommendations = []
        try:
            # Add recommendations based on indicator thresholds
            if indicators.get("focus_intensity", 0) > 0.7:
                recommendations.append(
                    "High focus intensity detected. Consider implementing breaks "
                    "and time management strategies."
                )

            if indicators.get("executive_load", 0) > 0.6:
                recommendations.append(
                    "Significant executive function load observed. Consider using "
                    "organizational tools and breaking tasks into smaller steps."
                )

            if indicators.get("interest_depth", 0) > 0.8:
                recommendations.append(
                    "Strong special interest patterns detected. Consider leveraging "
                    "these interests for learning and engagement."
                )

            if indicators.get("sensory_sensitivity", 0) > 0.5:
                recommendations.append(
                    "Moderate to high sensory sensitivity indicated. Consider "
                    "environmental adjustments and sensory management strategies."
                )

            if indicators.get("social_complexity", 0) > 0.6:
                recommendations.append(
                    "Complex social interaction patterns observed. Consider using "
                    "explicit communication strategies and seeking clarification."
                )

        except Exception as e:
            self.logger.error(f"Error generating recommendations: {e}")

        return recommendations

def analyze_conversation_patterns(conversation: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to analyze patterns in a single conversation.

    Args:
        conversation: Conversation data dictionary

    Returns:
        Dictionary containing pattern analysis results
    """
    analyzer = PatternAnalyzer()
    return analyzer.analyze_patterns(conversation)
