//index.js

import express from 'express';
import cors from 'cors';
import graphRoutes from './routes/graphRoutes.js';
import statsRoutes from './routes/statsRoutes.js';
import authRoutes from './routes/authRoutes.js';
import documentsRoutes from './routes/documentsRoutes.js';

const app = express();
const port = process.env.PORT || 4000;

app.use(cors());
app.use(express.json());

// Intégration des routes
app.use('/api/graph', graphRoutes);
app.use('/api/stats', statsRoutes);
app.use('/api/auth', authRoutes);
app.use('/api/documents', documentsRoutes);

app.listen(port, () => {
    console.log(`Backend is running on http://localhost:${port}`);
});