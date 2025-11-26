"""
The Society class models an artificial community of agents with individual characteristics and behavioral patterns.

Each agent has:
- personality: a description of the agent's personality (name, age, occupation, etc.)
- pattern: behavioral and social habits
- trust_id: the identifier of another agent they trust
- trust_percent: the degree of trust in the specified agent (0-100)

Key features of the class:
1. Generation of a society based on a textual description and size.
2. Simulation of the society's reaction to an advertisement, taking into account agents' characteristics and the platform.
3. Calculation of the influence of trust relationships between agents on their reactions.
4. Formation of recommendations to improve the society's response to the message.

Methods:
- simulate(message, channel): simulates the society's reactions to a message on the specified platform.
- get_metrics(): returns the average response of the society and recommendations for improvement.
- get_society(): returns a list of all agents in the society.
"""

from society import Society


__all__ = [
    Society
]
