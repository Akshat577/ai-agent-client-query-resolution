import asyncio
import uuid
from src.db.models import ClientProfile, Conversation, Message, ResolutionMetric
from src.db.session import AsyncSessionLocal, init_db
from src.utils.logger import logger


async def seed_data():
    """Seed sample enterprise clients and baseline metrics."""
    logger.info("[Seed] Initializing database tables...")
    await init_db()

    async with AsyncSessionLocal() as session:
        # Check if already seeded
        existing = await session.get(ClientProfile, "CLI-8841")
        if existing:
            logger.info("[Seed] Database already seeded. Skipping.")
            return

        logger.info("[Seed] Creating sample enterprise client profiles...")
        clients = [
            ClientProfile(
                id="CLI-8841",
                company_name="Hamamatsu Precision Instruments Co., Ltd.",
                tier="ENTERPRISE",
                sla_hours=2,
                contact_email="procurement@hamamatsu-pi.jp"
            ),
            ClientProfile(
                id="CLI-5102",
                company_name="Sakurai Industrial Automation G.K.",
                tier="ENTERPRISE",
                sla_hours=4,
                contact_email="tech-support@sakurai-auto.jp"
            ),
            ClientProfile(
                id="CLI-1029",
                company_name="Yamaha Advanced Mobility Division",
                tier="ENTERPRISE",
                sla_hours=1,
                contact_email="robotics-dx@yamaha-motor.jp"
            )
        ]
        session.add_all(clients)

        # Baseline resolution metrics
        conv_id = str(uuid.uuid4())
        conv = Conversation(
            id=conv_id,
            client_id="CLI-8841",
            title="SLA Uptime Inquiries for Q3",
            status="RESOLVED"
        )
        session.add(conv)

        metric = ResolutionMetric(
            conversation_id=conv_id,
            automated_resolution=True,
            human_escalated=False,
            turns_count=2,
            resolution_time_seconds=1.1,
            feedback_score=5
        )
        session.add(metric)

        await session.commit()
        logger.info("[Seed] Successfully seeded 3 enterprise clients and baseline metrics.")


if __name__ == "__main__":
    asyncio.run(seed_data())
