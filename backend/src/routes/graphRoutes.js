import { Router } from 'express';
import { getCitizenDetails, getCitizenRelations, searchUniqueCitizen, searchByActNumber } from '../controllers/graphController.js';

const router = Router();

router.get('/citoyens/:uid', getCitizenDetails);
router.get('/relations/:uid', getCitizenRelations);
router.get('/search/person', searchUniqueCitizen);
router.get('/search/by-act', searchByActNumber);

export default router;