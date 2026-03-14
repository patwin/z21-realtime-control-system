FROM node:25-alpine as builder

WORKDIR /frontend-service

COPY package*.json ./

RUN npm cache clean --force && npm install --force

COPY . .

RUN npm run build

FROM nginx:alpine

COPY --from=builder /frontend-service/dist/frontend-service/browser  /usr/share/nginx/html

CMD ["nginx", "-g", "daemon off;"]
