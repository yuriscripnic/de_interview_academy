"""Shared FastAPI dependencies."""

from fastapi import Request

from app.config import Settings
from app.shared.services.leetcode_bank import LeetCodeBank


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_leetcode_bank(request: Request) -> LeetCodeBank:
    return request.app.state.leetcode_bank
