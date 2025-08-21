import { Router } from 'express';
import { submitDocuments } from '../controllers/documentsController.js';
import multer from 'multer';

// Configuration de multer pour la gestion des fichiers
const upload = multer({ dest: 'uploads/' });

const router = Router();

// Utilisez upload.single('document') pour un seul fichier ou .array() pour plusieurs
router.post('/submit', upload.single('document'), submitDocuments);

export default router;