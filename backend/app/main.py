from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.config import Settings
from app.de.api import catalog as de_catalog
from app.de.api import interview as de_interview
from app.de.api import profile as de_profile
from app.de.api import questions as de_questions
from app.de.api import quiz as de_quiz
from app.de.api import tutor as de_tutor
from app.de.content.registry import ContentRegistry as DeContentRegistry
from app.de.content.registry import load_content as load_de_content
from app.de.models import DeBase
from app.de.services.progress import ProgressService as DeProgressService
from app.dsa.api import catalog as dsa_catalog
from app.dsa.api import interview as dsa_interview
from app.dsa.api import playground as dsa_playground_api
from app.dsa.api import problems as dsa_problems
from app.dsa.api import profile as dsa_profile
from app.dsa.api import quiz as dsa_quiz
from app.dsa.api import tutor as dsa_tutor
from app.dsa.content.registry import ContentRegistry as DsaContentRegistry
from app.dsa.content.registry import load_content as load_dsa_content
from app.dsa.content.registry import validate_technique_projects
from app.dsa.models import DsaBase
from app.dsa.playground.loader import PlaygroundRegistry, load_playground
from app.shared.api import leetcode, meta
from app.shared.db.base import SharedBase
from app.shared.db.session import create_engine, init_db, session_factory
from app.shared.services.leetcode_bank import LeetCodeBank
from app.shared.services.tutor_providers import build_provider


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        dsa_engine = create_engine(settings.dsa_db_path)
        de_engine = create_engine(settings.de_db_path)
        shared_engine = create_engine(settings.leetcode_db_path)
        await init_db(settings.dsa_db_path, engine=dsa_engine, base=DsaBase)
        await init_db(settings.de_db_path, engine=de_engine, base=DeBase)
        await init_db(
            settings.leetcode_db_path, engine=shared_engine, base=SharedBase
        )
        app.state.settings = settings
        app.state.timezone = settings.tz
        app.state.dsa_engine = dsa_engine
        app.state.de_engine = de_engine
        app.state.shared_engine = shared_engine
        app.state.dsa_session_factory = session_factory(
            settings.dsa_db_path, engine=dsa_engine
        )
        app.state.de_session_factory = session_factory(
            settings.de_db_path, engine=de_engine
        )
        app.state.shared_session_factory = session_factory(
            settings.leetcode_db_path, engine=shared_engine
        )

        dsa_content = DsaContentRegistry(load_dsa_content(settings.dsa_content_dir))
        dsa_playground = PlaygroundRegistry(
            load_playground(settings.dsa_content_dir / "playground")
        )
        validate_technique_projects(
            dsa_content.bundle,
            {project.meta.slug for project in dsa_playground.projects()},
        )
        de_content = DeContentRegistry(load_de_content(settings.de_content_dir))
        app.state.dsa_content = dsa_content
        app.state.dsa_playground = dsa_playground
        app.state.de_content = de_content
        app.state.de_progress = DeProgressService(
            de_content, app.state.de_session_factory, settings.tz
        )
        app.state.leetcode_bank = LeetCodeBank(app.state.shared_session_factory)
        app.state.tutor_provider = build_provider(settings)
        try:
            yield
        finally:
            await dsa_engine.dispose()
            await de_engine.dispose()
            await shared_engine.dispose()

    app = FastAPI(
        title="DE Interview Academy",
        version=settings.app_version,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.cors_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(meta.router)
    app.include_router(leetcode.router)
    # DSA domain
    app.include_router(dsa_catalog.router)
    app.include_router(dsa_problems.router)
    app.include_router(dsa_profile.router)
    app.include_router(dsa_quiz.router)
    app.include_router(dsa_tutor.router)
    app.include_router(dsa_interview.router)
    app.include_router(dsa_playground_api.router)
    # DE domain
    app.include_router(de_catalog.router)
    app.include_router(de_questions.router)
    app.include_router(de_profile.router)
    app.include_router(de_quiz.router)
    app.include_router(de_tutor.router)
    app.include_router(de_interview.router)

    dist = settings.frontend_dist
    if dist is not None and (dist / "index.html").is_file():
        root = dist.resolve()

        @app.get("/{full_path:path}")
        async def serve_frontend(full_path: str) -> FileResponse:
            if full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="Not found")
            candidate = (dist / full_path).resolve() if full_path else root
            if (
                full_path
                and candidate.is_file()
                and candidate.is_relative_to(root)
            ):
                return FileResponse(candidate)
            return FileResponse(dist / "index.html")

    return app


app = create_app()
