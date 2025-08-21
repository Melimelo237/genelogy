import { Router } from 'express';
import { getDemographicStats, getPeriodStats, getPrediction } from '../controllers/statsController.js';

const router = Router();

router.get('/stats/demographie', getDemographicStats);
router.get('/stats/births-by-period', getPeriodStats);
router.get('/stats/predict', getPrediction);

export default router;