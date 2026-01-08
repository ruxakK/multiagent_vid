from livekit.agents import Agent
from livekit.agents.job import get_job_context
from livekit.agents.llm import function_tool
from livekit import api

class GenericAgent(Agent):
    # Automatically greet the user when entering the call
    async def on_enter(self):
        self.session.generate_reply()
    
    # Automatically end the conversation when user requests it
    @function_tool
    async def end_conversation(self):
        """call this function when the user wants to end the conversation"""
        self.session.interrupt()

        await self.session.generate_reply(
            instructions=f"say goodbye", allow_interruptions=False
        )

        job_ctx = get_job_context()
        await job_ctx.api.room.delete_room(api.DeleteRoomRequest(room=job_ctx.room.name))