import logging
import time
import threading
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

# Global variables for model and tokenizer
tokenizer: Optional[AutoTokenizer] = None
model: Optional[AutoModelForCausalLM] = None
model_loaded = False
loading_in_progress = False

app = FastAPI(
    title="LLM Server",
    description="Simple LLM server using FastAPI and Qwen model",
    version="1.0.0"
)

# Add CORS middleware để Streamlit có thể gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Cho phép tất cả origins (có thể restrict trong production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4096, description="Input prompt for text generation")
    max_tokens: int = Field(default=256, ge=1, le=2048, description="Maximum number of tokens to generate")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    do_sample: bool = Field(default=True, description="Whether to use sampling")


class GenerateResponse(BaseModel):
    response: str
    prompt: str
    max_tokens: int


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_name: str


def heartbeat_logger():
    """Log heartbeat messages while model is loading"""
    global loading_in_progress
    elapsed = 0
    while loading_in_progress:
        time.sleep(30)  # Log every 30 seconds
        if loading_in_progress:
            elapsed += 30
            minutes = elapsed // 60
            seconds = elapsed % 60
            logger.info(f"  ⏳ Still loading... ({minutes}m {seconds}s elapsed)")


def load_model():
    """Load the model and tokenizer"""
    global tokenizer, model, model_loaded, loading_in_progress
    start_time = time.time()
    loading_in_progress = True
    
    # Start heartbeat logger in background
    heartbeat_thread = threading.Thread(target=heartbeat_logger, daemon=True)
    heartbeat_thread.start()
    
    try:
        logger.info(f"Loading model: {MODEL_NAME}")
        
        # Step 1: Load tokenizer
        logger.info("Step 1/2: Loading tokenizer...")
        tokenizer_start = time.time()
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        tokenizer_time = time.time() - tokenizer_start
        logger.info(f"✓ Tokenizer loaded successfully ({tokenizer_time:.2f}s)")
        
        # Step 2: Load model
        logger.info("Step 2/2: Loading model weights...")
        logger.info("  → This may take 1-5 minutes depending on:")
        logger.info("     - First run: Downloading model from Hugging Face (~3GB)")
        logger.info("     - Loading into GPU/CPU memory")
        logger.info("  → Please wait, this is normal...")
        logger.info(f"  → Started at {time.strftime('%H:%M:%S')}")
        logger.info("  → Progress updates every 30 seconds...")
        
        model_start = time.time()
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            dtype=torch.float16,
            device_map="auto"
        )
        loading_in_progress = False  # Stop heartbeat
        model_time = time.time() - model_start
        model_loaded = True
        
        device = next(model.parameters()).device
        total_time = time.time() - start_time
        
        logger.info(f"✓ Model loaded successfully on device: {device}")
        logger.info(f"✓ Model loading took {model_time:.2f}s (total: {total_time:.2f}s)")
        logger.info("✓ Server is ready to accept requests!")
    except torch.cuda.OutOfMemoryError as e:
        loading_in_progress = False
        logger.error(f"✗ CUDA Out of Memory: {str(e)}")
        logger.error("  → Try reducing model size or using CPU")
        model_loaded = False
        raise
    except Exception as e:
        loading_in_progress = False
        logger.error(f"✗ Error loading model: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        model_loaded = False
        raise


@app.on_event("startup")
async def startup_event():
    """Load model on server startup"""
    try:
        load_model()
    except Exception as e:
        logger.error(f"Failed to load model on startup: {str(e)}")
        logger.warning("Server will start but /generate endpoint will not work until model is loaded")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if model_loaded else "unhealthy",
        model_loaded=model_loaded,
        model_name=MODEL_NAME if model_loaded else "not loaded"
    )


@app.post("/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest):
    """Generate text from prompt"""
    if not model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Model is not loaded. Please check server logs."
        )
    
    if not tokenizer or not model:
        raise HTTPException(
            status_code=500,
            detail="Model or tokenizer not initialized"
        )
    
    try:
        logger.info(f"Generating text for prompt (length: {len(req.prompt)})")
        
        # Format prompt using chat template if available
        if hasattr(tokenizer, 'apply_chat_template') and tokenizer.chat_template:
            messages = [{"role": "user", "content": req.prompt}]
            formatted_prompt = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
        else:
            formatted_prompt = req.prompt
        
        # Tokenize input
        inputs = tokenizer(formatted_prompt, return_tensors="pt").to(model.device)
        
        # Generate
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=req.max_tokens,
                temperature=req.temperature,
                do_sample=req.do_sample,
                pad_token_id=tokenizer.eos_token_id if tokenizer.pad_token_id is None else tokenizer.pad_token_id
            )
        
        # Decode response
        # Only decode the newly generated tokens (skip the input prompt)
        generated_tokens = outputs[0][inputs['input_ids'].shape[1]:]
        text = tokenizer.decode(generated_tokens, skip_special_tokens=True)
        
        logger.info(f"Generated {len(text)} characters")
        
        return GenerateResponse(
            response=text,
            prompt=req.prompt,
            max_tokens=req.max_tokens
        )
    
    except torch.cuda.OutOfMemoryError:
        logger.error("CUDA out of memory")
        raise HTTPException(
            status_code=507,
            detail="Insufficient GPU memory"
        )
    except Exception as e:
        logger.error(f"Error during generation: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Generation failed: {str(e)}"
        )


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "LLM Server API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "generate": "/generate (POST)"
        }
    }
