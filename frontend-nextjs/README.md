# 🧠 AI Cost Detection Frontend - Next.js TypeScript

Professional TypeScript-based Next.js frontend for the Multi-Modal AI Cost Detection System.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- npm or yarn
- Backend API running on `http://localhost:8001`

### Installation

```bash
# Install dependencies
npm install

# Set environment variables
cp .env.example .env.local
# Edit .env.local and update API_URL if needed

# Start development server
npm run dev

# Open http://localhost:3000
```

### Build for Production

```bash
npm run build
npm start
```

## 📁 Project Structure

```
frontend-nextjs/
├── app/                      # Next.js app directory
│   ├── layout.tsx           # Root layout
│   ├── page.tsx             # Dashboard (home)
│   ├── calculator/          # Cost calculator page
│   ├── comparator/          # Model comparator page
│   ├── predictor/           # Spending predictor page
│   └── optimizer/           # Model optimizer page
├── components/              # Reusable React components
│   ├── Navbar.tsx
│   ├── StatCard.tsx
│   ├── FormGroup.tsx
│   ├── Alert.tsx
│   ├── PageLayout.tsx
│   └── ChartCard.tsx
├── lib/                     # Utility libraries
│   ├── api-client.ts       # TypeScript API client
│   ├── store.ts            # Zustand store management
│   └── utils.ts            # Helper functions
├── styles/                  # Global CSS
│   └── globals.css         # Tailwind + custom styles
├── public/                  # Static files
├── tailwind.config.js       # Tailwind configuration
├── tsconfig.json           # TypeScript configuration
└── package.json            # Dependencies
```

## 🛠️ Tech Stack

- **Framework**: Next.js 14
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State**: Zustand
- **HTTP**: Axios
- **Charts**: Chart.js with React wrapper
- **Notifications**: React Hot Toast

## 📄 Pages Overview

### Dashboard (`/`)
- System health status
- Quick stats overview
- Navigation to all features

### Cost Calculator (`/calculator`)
- Select provider and model
- Enter token counts
- View detailed cost breakdown
- Support for multiple modalities

### Model Comparator (`/comparator`)
- Compare all available models
- See cost differences
- Find cheapest option
- View quality ratings

### Cost Predictor (`/predictor`)
- Input historical daily costs
- Get monthly spending forecast
- View trend analysis
- Confidence scores
- Smart recommendations

### Model Optimizer (`/optimizer`)
- Describe your task
- Set quality requirements
- Get AI-powered recommendations
- Compare alternatives
- See potential savings

## 🔌 API Integration

The frontend connects to the FastAPI backend via `lib/api-client.ts`:

```typescript
// Example: Calculate cost
const result = await apiClient.calculateCost({
  provider: 'openai',
  model: 'gpt-4o',
  input_tokens: 1000,
  output_tokens: 500,
});
```

All API methods are fully typed with TypeScript interfaces.

## 🎨 Styling

Using Tailwind CSS with custom components:

- Dark theme optimized for developer experience
- Responsive design (mobile, tablet, desktop)
- Custom Tailwind layer components for consistency
- Smooth animations and transitions

## 🗂️ State Management

Using Zustand for lightweight, efficient state:

- `useSystemStore` - App-wide state
- `useCostStore` - Cost calculator state
- `usePredictionStore` - Prediction state
- `useRecommendationStore` - Optimization state

## 🔒 Environment Variables

Create `.env.local`:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8001
```

## 📚 Type Safety

Full TypeScript support with:
- Strict mode enabled
- Interface definitions for all API responses
- Type-safe API client
- Component prop typing
- Zustand store typing

## 🚦 Development Commands

```bash
npm run dev        # Development server
npm run build      # Production build
npm start          # Production server
npm run lint       # ESLint check
npm run type-check # TypeScript check
```

## 📦 Key Dependencies

- **next**: React framework
- **typescript**: Language
- **tailwindcss**: Styling
- **zustand**: State management
- **axios**: HTTP client
- **chart.js**: Charts
- **react-hot-toast**: Notifications

## 🌐 Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## 📝 Code Style

- ESLint configured
- Prettier formatting
- TypeScript strict mode
- Component-based architecture
- Functional components with hooks

## 🤝 Contributing

Contributions welcome! Please follow:
- TypeScript best practices
- Component composition patterns
- Mobile-first responsive design
- Meaningful commit messages

## 📄 License

MIT License
