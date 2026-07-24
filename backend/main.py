from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.barcode import router as barcode_router
from app.api.cart import router as cart_router
from app.api.catalog import router as catalog_router
from app.api.customer import router as customer_router
from app.api.dropship import router as dropship_router
from app.api.health import router as health_router
from app.api.order import router as order_router
from app.api.stock import availability_router, router as stock_router
from app.core.config import settings

app = FastAPI(
    title="E-commerce Omnichannel API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(catalog_router, prefix="/api")
app.include_router(customer_router, prefix="/api")
app.include_router(stock_router, prefix="/api")
app.include_router(availability_router, prefix="/api")
app.include_router(cart_router, prefix="/api")
app.include_router(order_router, prefix="/api")
app.include_router(dropship_router, prefix="/api")
app.include_router(barcode_router, prefix="/api")
