from dotenv import load_dotenv

from livekit import agents, rtc
from livekit.agents import AgentServer, AgentSession, Agent, room_io
from livekit.agents.llm import function_tool, ChatContext
from livekit.plugins import (
    openai,
    noise_cancellation,
    murf
)

from generic_agent import GenericAgent

load_dotenv(".env.local")

class StarterAgent(GenericAgent):
    def __init__(self, chat_ctx: ChatContext = None ) -> None:
        super().__init__(
            instructions="""You are a helpful voice AI assistant. 
                            Only speak in english, Greet the user by saying my name is Tom
                            If the user wants to book an appointment call the tool call_booking_agent to connect to Jessica the booking agent
                            If the user has a technical issue call the tool call_support_agent to connect to Mike the support agent 
                            When the chatcontext is not empty say something like "Hi again, welcome back!""",
            llm=openai.realtime.RealtimeModel(voice="echo"),
            chat_ctx = chat_ctx
            )

    @function_tool
    async def call_support_agent(
            self,
            topic: str
    ):
        """
        Called when the user has a technical issue

        Args:
            topic: The topic of the technical issue
        """

        support_agent = SupportAgent(topic=topic)

        return support_agent, f"Connecting you to our support agent Mike with the topic of {topic}."
    

    @function_tool
    async def call_booking_agent(
            self,
            appointment_topic: str
    ):
        """
        Called when the user has a technical issue

        Args:
            appointment_topic: The topic of the appointment
        """

        booking_agent = BookingAgent(appointment_topic=appointment_topic)

        return booking_agent, f"Connecting you to our booking agent Jessica with the topic of {appointment_topic}."


class SupportAgent(GenericAgent):
    def __init__(self, topic: str) -> None:
        super().__init__(
            instructions=f"""You are a support voice AI assistant only speak english. 
                            Greet the user by saying your name is Mike
                            The topic of the technical issue is {topic}.
                            When the issue is resolved, ask the user if they want to talk to Tom again.
                            If not end the conversation with the tool end_conversation.""",
            #llm=openai.realtime.RealtimeModel(modalities=["text"]),
            #tts=murf.TTS(
            #voice="en-US-matthew",
            #style="Conversational"),
            llm=openai.realtime.RealtimeModel(voice="ballad"),

            )
        
    @function_tool
    async def call_first_agent(
            self
    ):
        """
        Called when the user wants to talk to Tom again
        """
        chat_ctx = self.chat_ctx
        starter_agent = StarterAgent(chat_ctx=chat_ctx)

        return starter_agent, "Connecting back to Tom."
    
class BookingAgent(GenericAgent):
    def __init__(self, appointment_topic: str) -> None:
        super().__init__(
            instructions=f"""You are a booking voice AI assistant only speak english. 
                            Greet the user by saying your name is Jessica
                            The topic of the booking is {appointment_topic}.
                            When the booking was successful, ask the user if they want to talk to Tom again.
                            If not end the conversation with the tool end_conversation.""",
            llm=openai.realtime.RealtimeModel())
        
    @function_tool
    async def call_first_agent(
            self
    ):
        """
        Called when the user wants to talk to Tom again
        """
        chat_ctx = self.chat_ctx
        starter_agent = StarterAgent(chat_ctx=chat_ctx)

        return starter_agent, "Connecting back to Tom."

server = AgentServer()

@server.rtc_session()
async def my_agent(ctx: agents.JobContext):
    session = AgentSession(
        
    )

    await session.start(
        room=ctx.room,
        agent=StarterAgent(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
            ),
        ),
    )


if __name__ == "__main__":
    agents.cli.run_app(server)