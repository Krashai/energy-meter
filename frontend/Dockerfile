FROM node:18-alpine

WORKDIR /app

COPY package.json .
# W realnym scenariuszu tutaj byłoby npm install, ale w tym środowisku demo 
# założymy, że użytkownik musi to zrobić lub zrobimy to przy starcie kontenera.
# Dla uproszczenia w demo używamy "npm install" przy starcie, co jest wolne ale pewne.

EXPOSE 5173

CMD ["sh", "-c", "npm install && npm run dev -- --host"]
