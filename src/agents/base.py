from typing import TypedDict, Optional
from langchain_core.messages import HumanMessage, AIMessage
from src.data.models import UserProfile, Product, ComparisonResult

class AgentState(TypedDict):
    messages: list
    user_profile: Optional[UserProfile]
    current_category: Optional[str]
    recommended_products: Optional[list[Product]]
    comparison_results: Optional[list[ComparisonResult]]
    pending_question: Optional[str]