#!/bin/bash

echo "🌱 AGRI_HEALER Vercel Deployment Script"
echo "======================================="

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "❌ Vercel CLI not found. Installing..."
    npm install -g vercel
fi

echo "✅ Vercel CLI found"

# Login to Vercel (if not already logged in)
echo "🔐 Checking Vercel authentication..."
vercel whoami || vercel login

# Deploy to Vercel
echo "🚀 Deploying AGRI_HEALER to Vercel..."
vercel --prod

echo "✅ Deployment complete!"
echo ""
echo "📝 Next Steps:"
echo "1. Set environment variables in Vercel dashboard:"
echo "   - GROQ_API_KEY: Your Groq API key"
echo "2. Test your deployment"
echo "3. Configure custom domain (optional)"
echo ""
echo "🌐 Your app should be live at the URL provided above!"