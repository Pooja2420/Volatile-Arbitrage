"""
FastAPI application entrypoint.

Run with: uvicorn volarb.api.main:app --reload
"""
from __future__ import annotations

from datetime import timedelta

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm

from ..config import settings
from .auth import authenticate, create_access_token, get_current_user
from .schemas import Token
from .routers import market, backtest

app = FastAPI(
    title="VolArb API",
    description="Volatility arbitrage research & backtesting service — IV vs. RV signal generation, "
                "delta-hedged option backtesting, and Black-Scholes pricing utilities.",
    version="0.1.0",
)

# CORS: locked to configured origins only, not "*" — this is a real API with
# an auth boundary, not a public playground.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    # Baseline security headers — not a substitute for a proper WAF/CSP
    # policy in front of this in production, but a sane default here.
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.post("/auth/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    if not authenticate(form_data.username, form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(
        subject=form_data.username,
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return Token(access_token=token)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/me")
def me(current_user: str = Depends(get_current_user)) -> dict:
    return {"username": current_user}


app.include_router(market.router)
app.include_router(backtest.router)
