from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship

from backend.database import Base

def moscow_now():
    return datetime.now(ZoneInfo("Europe/Moscow"))
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    last_login_at = Column(DateTime, nullable=True)

    portfolios = relationship("Portfolio", back_populates="user", cascade="all, delete-orphan")
    predictions = relationship("PredictionHistory", back_populates="user")
    reset_codes = relationship("PasswordResetCode", back_populates="user", cascade="all, delete-orphan")


class PasswordResetCode(Base):
    __tablename__ = "password_reset_codes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    code = Column(String, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="reset_codes")


class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    name = Column(String, nullable=False)

    user = relationship("User", back_populates="portfolios")
    assets = relationship("PortfolioAsset", back_populates="portfolio", cascade="all, delete-orphan")
    predictions = relationship("PredictionHistory", back_populates="portfolio")
    created_at = Column(DateTime, default=moscow_now, nullable=False)


class PortfolioAsset(Base):
    __tablename__ = "portfolio_assets"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)

    ticker = Column(String, nullable=False)
    weight = Column(Float, nullable=True)

    portfolio = relationship("Portfolio", back_populates="assets")


class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=True)

    ticker = Column(String, nullable=False)

    class_id = Column(Integer, nullable=False)
    category = Column(String, nullable=False)
    signal_level = Column(String, nullable=False)
    recommendation = Column(Text, nullable=False)
    confidence = Column(Float, nullable=False)

    created_at = Column(DateTime, default=moscow_now, nullable=False)

    user = relationship("User", back_populates="predictions")
    portfolio = relationship("Portfolio", back_populates="predictions")


class RetrainHistory(Base):
    __tablename__ = "retrain_history"

    id = Column(Integer, primary_key=True, index=True)

    accuracy = Column(Float, nullable=True)
    dataset_size = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=moscow_now, nullable=False)