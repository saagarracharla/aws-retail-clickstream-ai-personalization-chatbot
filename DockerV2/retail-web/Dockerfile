# Use Node.js image
FROM node:18-alpine

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Expose the dev server port (change 8080 if yours uses another port)
EXPOSE 8080

# Run the dev server
CMD ["npm", "run", "dev"]
