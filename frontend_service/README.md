# Foody Crawl Project - Frontend Service

## Overview
This is the frontend service for the Foody Crawl Project, built with modern web technologies to provide a user-friendly interface for interacting with the crawling and database services.

## Tech Stack
- **React** (v19.1.0) - Frontend framework
- **TypeScript** - Programming language
- **Vite** - Build tool and development server
- **TailwindCSS** - Utility-first CSS framework
- **React Router DOM** - Client-side routing
- **Axios** - HTTP client
- **React Toastify** - Toast notifications
- **HeadlessUI** - Unstyled, accessible UI components
- **HeroIcons** - Beautiful hand-crafted SVG icons

## Prerequisites
- Node.js (Latest LTS version recommended)
- npm or yarn package manager

## Project Setup

1. **Install Dependencies**
   ```bash
   npm install
   # or
   yarn install
   ```

2. **Development Server**
   ```bash
   npm run dev
   # or
   yarn dev
   ```
   This will start the development server at `http://localhost:5173`

3. **Build for Production**
   ```bash
   npm run build
   # or
   yarn build
   ```

4. **Preview Production Build**
   ```bash
   npm run preview
   # or
   yarn preview
   ```

## Project Structure
```
frontend_service/
├── src/              # Source code
├── public/           # Static assets
├── openapi/          # OpenAPI specifications
├── vite.config.ts    # Vite configuration
├── tsconfig.json     # TypeScript configuration
├── tailwind.config.js # Tailwind CSS configuration
└── package.json      # Project dependencies and scripts
```

## API Integration
The project uses OpenAPI TypeScript code generation for type-safe API calls:
- Crawling Service API integration (`openapi.crawling.config.ts`)
- Database Service API integration (`openapi.database.config.ts`)

## Available Scripts
- `dev`: Start development server
- `build`: Build for production
- `lint`: Run ESLint for code quality
- `preview`: Preview production build locally

## Code Quality
- ESLint for code linting
- TypeScript for type safety
- Proper code formatting and organization

## Contributing
1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License
This project is proprietary and confidential.
