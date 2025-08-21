// statsRoutes.js

import { Router } from 'express';
// Assurez-vous d'importer les fonctions du contrôleur
import { getDemographicStats, getPeriodStats, getPrediction } from '../controllers/statsController.js';

const router = Router();

// Les chemins des routes ne doivent pas inclure le préfixe '/stats' car il est déjà géré par app.use()
// dans votre fichier index.js.
router.get('/demographie', getDemographicStats);
router.get('/births-by-period', getPeriodStats);
router.get('/predict', getPrediction);

export default router;