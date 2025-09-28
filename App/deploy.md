# AGRI_HEALER Vercel Deployment Guide

## Prerequisites
1. Install Vercel CLI: `npm install -g vercel`
2. Create a Vercel account at https://vercel.com

## Deployment Steps

### 1. Login to Vercel
```bash
vercel login
```

### 2. Deploy the Application
```bash
vercel
```

### 3. Set Environment Variables
After deployment, set the environment variable in Vercel dashboard:
- Go to your project dashboard on Vercel
- Navigate to Settings > Environment Variables
- Add: `GROQ_API_KEY` with your actual Groq API key

### 4. Redeploy (if needed)
```bash
vercel --prod
```

## Important Notes

1. **File Size Limitations**: Vercel has a 50MB limit for serverless functions. The PyTorch model (`trained_model.pth`) might be too large.

2. **Alternative Solutions**:
   - Use a smaller model or model compression
   - Store the model in cloud storage (AWS S3, Google Cloud Storage)
   - Use Vercel's Edge Functions for lighter workloads

3. **Environment Variables**:
   - Never commit API keys to version control
   - Use Vercel's environment variables for sensitive data

## Troubleshooting

### Large Model File Issue
If the model file is too large, consider:
```python
# Load model from URL instead of local file
import requests
import torch

def load_model_from_url():
    model_url = "https://your-storage-url/trained_model.pth"
    response = requests.get(model_url)
    model = torch.load(BytesIO(response.content), map_location='cpu')
    return model
```

### Memory Limitations
For production deployment, consider:
- Using Vercel Pro for higher limits
- Implementing model caching
- Using lighter ML frameworks like ONNX

## Production Checklist
- [ ] Remove debug mode
- [ ] Set proper environment variables
- [ ] Test all routes
- [ ] Optimize model loading
- [ ] Add error handling
- [ ] Configure custom domain (optional)