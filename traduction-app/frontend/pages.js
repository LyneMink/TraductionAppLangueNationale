
// --------------Éléments DOM-------------------------
let currentSentenceElement = document.getElementById('current_Sentence');
const targetLanguageSelect = document.getElementById('target-language');
const userTranslationTextarea = document.getElementById('user-translation');
const startRecordingButton = document.getElementById('start-recording');
const stopRecordingButton = document.getElementById('stop-recording');
const recordingStatusElement = document.getElementById('recording-status');
const playButton = document.getElementById('play-btn');
const pauseButton = document.getElementById('pause-btn');
const replayButton = document.getElementById('replay-btn');
const deleteButton = document.getElementById('delete-btn');
const submitTranslationButton = document.getElementById('submit-translation');
const noSentencesDiv = document.getElementById('no-sentences');
console.log('elements DOM initialises')
// -----------------varaible globale------------------

let currentSentence = null;
let currentUserId = null;
let availableLanguages = [];

let mediaRecorder = null;
let audioChunks = [];
let audioBlob = null;
let audioUrl = null;
let isRecording = false;

let audioElement = null;
let audioContext = null;
let analyser = null;
let dataArray = null;
let canvasContext = null;
let visualizationInterval = null;
let audioDuration = 0;
let audioCurrentTime = 0;

//------------Fonctions -----------------------

function checkUserSession() {
    const userId = localStorage.getItem('user_id');
    const userData = localStorage.getItem('user_data');
    
    console.log("User ID from storage:", userId);
    
    
}

function showPhrasesPage() {
    window.location.href = "pages.html"
}

function showError(message) {
    console.error('Erreur:', message);
    alert(message);
}

// ---Fonctions formulaire ----
document.getElementById('btn-form')?.addEventListener('click', async function(event) {
    event.preventDefault();
    console.log("Soumission du formulaire");
    
    const userData = {
        username: document.getElementById('user-name').value,
        email: document.getElementById('user-email').value,
        language: document.getElementById('user-langue').value,
        role: document.getElementById('user-role').value
    };
    
    try {
        const response = await registerUser(userData);
        
        if (response.user_id) {
            localStorage.setItem('user_id', response.user_id);
            localStorage.setItem('user_data', JSON.stringify(userData));
            console.log("Inscription réussie");
            alert('Utilisateur enregistré avec succès !');
            
            showPhrasesPage();
        } else {
            showError(response.message || 'Erreur lors de l\'inscription');
        }
    } catch (error) {
        showError('Erreur de connexion au serveur: ' + error.message);
    }
});

async function registerUser(userData) {
    try {
        const response = await fetch('http://localhost:5000/users', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(userData)
        });
        
        return await response.json();
    } catch (error) {
        return { success: false, message: error.message };
    }
}


// ===== FONCTIONS FORMULAIRE =====
document.getElementById('btn-form')?.addEventListener('click', async function(event) {
    event.preventDefault();
    console.log("Soumission du formulaire");
    
    const userData = {
        username: document.getElementById('user-name').value,
        email: document.getElementById('user-email').value,
        language: document.getElementById('user-langue').value,
        role: document.getElementById('user-role').value
    };
    
    try {
        const response = await registerUser(userData);
        
        if (response.user_id) {
            localStorage.setItem('user_id', response.user_id);
            localStorage.setItem('user_data', JSON.stringify(userData));
            console.log("Inscription réussie");
            showPhrasesPage();
        } else {
            showError(response.message || 'Erreur lors de l\'inscription');
        }
    } catch (error) {
        showError('Erreur de connexion au serveur: ' + error.message);
    }
});

async function registerUser(userData) {
    try {
        const response = await fetch('http://localhost:5000/users', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(userData)
        });
        
        return await response.json();
    } catch (error) {
        return { success: false, message: error.message };
    }
}

// ===== FONCTIONS LANGUE ET PHRASES =====
async function loadLanguages() {
    try {
        console.log('Chargement des langues...');
        const response = await fetch('http://localhost:5000/languages');
        
        if (!response.ok) {
            throw new Error('Erreur lors du chargement des langues');
        }
        
        const data = await response.json();
        availableLanguages = data;
        populateLanguageSelector(data);
        
    } catch (error) {
        console.error('Erreur chargement langues:', error);
    }
}

function populateLanguageSelector(languages) {
    if (!targetLanguageSelect) {
        console.error('Selecteur de langue non trouvé');
        return;
    }
    
    targetLanguageSelect.innerHTML = '<option value="">Choisissez votre langue</option>';
    
    languages.forEach(language => {
        const option = document.createElement('option');
        option.value = language.id;
        option.textContent = language.name;
        targetLanguageSelect.appendChild(option);
    });
    
    console.log('Selecteur de langue rempli avec', languages.length, 'langues');
}


async function loadRandomUntranslatedSentence() {
    try {
        console.log('Tentative de chargement des phrases...');
        
        if (!currentUserId) {
            console.error('Aucun ID utilisateur');
            if (currentSentenceElement) {
                currentSentenceElement.textContent = 'ID utilisateur manquant';
            }
            return;
        }
        
        console.log('Chargement des phrases pour user:', currentUserId);
        if (currentSentenceElement) {
            currentSentenceElement.textContent = 'Chargement...';
        }
        
        const response = await fetch(`http://localhost:5000/sentences?user_id=${currentUserId}`);
        console.log('Status de la réponse:', response.status);
        
        if (!response.ok) {
            throw new Error(`Erreur serveur: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('Données reçues:', data);
        
        if (data.success === false) {
            throw new Error(data.error || 'Erreur du serveur');
        }
        
        if (data.data && data.data.length > 0) {
            const randomIndex = Math.floor(Math.random() * data.data.length);
            currentSentence = data.data[randomIndex];
            if (currentSentenceElement) {
                currentSentenceElement.textContent = currentSentence.sentence_source;
            }
            console.log('Phrase affichée:', currentSentence.sentence_source);
        } else {
            if (currentSentenceElement) {
                currentSentenceElement.textContent = 'Aucune phrase à traduire';
            }
            console.log('Aucune phrase disponible');
        }
        
    } catch (error) {
        console.error('Erreur:', error);
        if (currentSentenceElement) {
            currentSentenceElement.textContent = 'Erreur de chargement';
        }
    }
}

// ===== FONCTIONS AUDIO =====
function initAudioVisualization() {
    const visualization = document.getElementById('audio-visualization');
    const canvas = document.getElementById('audio-waveform');
    
    if (!visualization) console.error('Element audio-visualization non trouvé');
    if (!canvas) console.error('Element audio-waveform non trouvé');
    
    if (!canvas) return;
    
    canvasContext = canvas.getContext('2d');
    canvasContext.clearRect(0, 0, canvas.width, canvas.height);
}

// Fonction pour vérifier la taille de l'audio
function getAudioSize(blob) {
    const sizeInBytes = blob.size;
    const sizeInKB = (sizeInBytes / 1024).toFixed(2);
    const sizeInMB = (sizeInBytes / (1024 * 1024)).toFixed(2);
    return { bytes: sizeInBytes, kb: sizeInKB, mb: sizeInMB };
}

async function startRecording() {
    try {
        console.log('Démarrage de l\'enregistrement audio...');
        
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
        analyser = audioContext.createAnalyser();
        analyser.fftSize = 256;
        dataArray = new Uint8Array(analyser.frequencyBinCount);
        
        const stream = await navigator.mediaDevices.getUserMedia({ 
            audio: { echoCancellation: true, noiseSuppression: true, sampleRate: 44100 } 
        });
        
        // Créer la source audio
        const source = audioContext.createMediaStreamSource(stream);
        source.connect(analyser);
        
        // Configurer le MediaRecorder
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        
        // Événement pour collecter les données audio
        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {audioChunks.push(event.data)};
        };
        
        // Événement pour collecter les données audio
        mediaRecorder.onstop = () => {
            audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            // Log de la taille de l'audio
            const size = getAudioSize(audioBlob);
            console.log(` Taille audio: ${size.kb} KB (${size.bytes} bytes)`);
            audioUrl = URL.createObjectURL(audioBlob);
            
            // Créer un élément audio pour la pré-écoute
            if (!audioElement) {
                audioElement = new Audio();
                audioElement.addEventListener('timeupdate', updateAudioTime);
                audioElement.addEventListener('loadedmetadata', () => {
                    audioDuration = audioElement.duration;
                    updateAudioTimeDisplay();
                });
            }
            audioElement.src = audioUrl;
            
            //Arrêter la visualisation
            stopVisualization();
            console.log('Enregistrement terminé');
            recordingStatusElement.textContent = 'fin Enregistrement  ✓';
        };
        
        // Démarrer l'enregistrement
        mediaRecorder.start();
        isRecording = true;
        
        // Afficher la visualisation
        const visualization = document.getElementById('audio-visualization');
        visualization.classList.remove('hidden');
        startRecordingButton.classList.add('recording-active');
        recordingStatusElement.textContent = '🎤 Enregistrement en cours...';
        console.log('Enregistrement démarré');
        
        // demarrer la visualisation
        startVisualization();
        
    } catch (error) {
        alert('Impossible d\'accéder au microphone');
    }
}


// audio small function
// demarrer 
function startVisualization() {
    if (!visualizationInterval) {
        visualizationInterval = setInterval(drawWaveform, 50);
    }
}
// Arrêter la visualisation
function stopVisualization() {
    if (visualizationInterval) {
        clearInterval(visualizationInterval);
        visualizationInterval = null;
    }
    const visualization = document.getElementById('audio-visualization');
    visualization.classList.add('hidden');
    startRecordingButton.classList.remove('recording-active');
    
    // Effacer le canvas
    if (canvasContext) {
        const canvas = document.getElementById('audio-waveform');
        canvasContext.clearRect(0, 0, canvas.width, canvas.height);
    }
}

// Dessiner la waveform
function drawWaveform() {
    if (!analyser || !canvasContext) return;
    
    const canvas = document.getElementById('audio-waveform');
    const width = canvas.width;
    const height = canvas.height;
    
    analyser.getByteTimeDomainData(dataArray);
    
    canvasContext.clearRect(0, 0, width, height);
    canvasContext.lineWidth = 2;
    canvasContext.strokeStyle = '#ff4757';
    canvasContext.beginPath();
    
    const sliceWidth = width / dataArray.length;
    let x = 0;
    
    for (let i = 0; i < dataArray.length; i++) {
        const v = dataArray[i] / 128.0;
        const y = v * height / 2;
        
        if (i === 0) {
            canvasContext.moveTo(x, y);
        } else {
            canvasContext.lineTo(x, y);
        }
        
        x += sliceWidth;
    }
    
    canvasContext.lineTo(canvas.width, canvas.height / 2);
    canvasContext.stroke();
}

// Mettre à jour le temps audio
function updateAudioTime() {
    if (audioElement) {
        audioCurrentTime = audioElement.currentTime;
        updateAudioTimeDisplay();
    }
}

// Afficher le temps audio
function updateAudioTimeDisplay() {
    const timeElement = document.getElementById('audio-time');
    if (!timeElement) return;
    
    const currentTimeFormatted = formatTime(audioCurrentTime);
    const durationFormatted = formatTime(audioDuration);
    
    timeElement.textContent = `${currentTimeFormatted} / ${durationFormatted}`;
}

// Fonction pour uploader l'audio
async function uploadAudio() {
    try {
        if (!audioBlob) {
            console.log('Aucun enregistrement audio à uploader');
            return null;
        }
        
        if (!currentUserId || !currentSentence || !targetLanguageSelect.value) {
            console.error('Données manquantes pour l\'upload audio');
            return null;
        }
        
        // Créer un FormData pour l'envoi du fichier
        const formData = new FormData();
        formData.append('audio_file', audioBlob, 'recording.webm');
        formData.append('user_id', currentUserId);
        formData.append('sentence_id', currentSentence.id);
        formData.append('language_id', targetLanguageSelect.value);
        
        console.log('Upload audio en cours...');
        
        // Envoyer l'audio au backend
        const response = await fetch('http://localhost:5000/audio', {
            method: 'POST',
            body: formData
            // Note: Ne pas mettre Content-Type header, le navigateur le fait automatiquement
        });
        
        const result = await response.json();
        console.log('Réponse upload audio:', result);
        
        if (response.ok && result.success) {
            console.log(' Audio uploadé avec succès, ID:', result.audio_id);
            return result;
        } else {
            // console.error(' Erreur upload audio:', result.error);
            throw new Error(result.error || 'Échec de l\'upload audio');
        }
        
    } catch (error) {
        // console.error('Erreur lors de l\'upload audio:', error);
        throw error;
    }
}

// Formater le temps (secondes → mm:ss)
function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

// Arrêter l'enregistrement
function stopRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        
        // Arrêter tous les tracks du stream
        if (mediaRecorder.stream) {
            mediaRecorder.stream.getTracks().forEach(track => track.stop());
        }
        
        // Fermer l'audio context
        if (audioContext) {
            audioContext.close();
            audioContext = null;
        }
    }
}

// Lecture de l'audio avec mise à jour du temps
function playRecording() {
    if (audioElement && audioUrl) {
        audioElement.play();
        console.log('Lecture de l\'audio');
        
        // Mettre à jour le temps en continu
        const timeUpdateInterval = setInterval(() => {
            if (audioElement.paused) {
                clearInterval(timeUpdateInterval);
            } else {
                updateAudioTime();
            }
        }, 100);
    }
}
// Pause de l'audio
function pauseRecording() {
    if (audioElement) {
        audioElement.pause();
        console.log('Audio mis en pause');
        updateAudioTime();
    }
}

// Réécouter l'audio
function replayRecording() {
    if (audioElement) {
        audioElement.currentTime = 0;
        audioElement.play();
        console.log('Réécoute de l\'audio');
    }
}

// Fonction pour supprimer l'audio enregistré
function deleteRecording(){
    console.log('Suppression de l\'audio')
    if(audioElement){
        audioElement.pause();
        audioElement.currentTime = 0;
    }

    // Réinitialiser les variables audio
    audioBlob = null;
    audioUrl = null;
    audioChunks = [];
    
    // Libérer la mémoire de l'URL
    if (audioUrl) {
        URL.revokeObjectURL(audioUrl);
        audioUrl = null;
    }
    
    // Réinitialiser la visualisation
    stopVisualization();
    
    // Mettre à jour l'interface
    if (recordingStatusElement) {
        recordingStatusElement.textContent = 'Audio supprimé';
        // Effacer le message après 2 secondes
        setTimeout(() => {
            if (recordingStatusElement.textContent === 'Audio supprimé') {
                recordingStatusElement.textContent = '';
            }
        }, 2000);
    }
    
    // Réinitialiser le temps audio
    audioCurrentTime = 0;
    audioDuration = 0;
    updateAudioTimeDisplay();
    
    // Désactiver les boutons de contrôle audio
    updateAudioControlsState();
    
    console.log('Audio supprimé avec succès');
}


// Mettre à jour l'état des boutons de contrôle audio

// ===== Fonction pour soumettre la traduction  =====
// Fonction pour soumettre la traduction et l'audio
async function submitTranslation() {
    try {
        console.log(' soumission debut ');
        
        // Validation des données
        if (!currentSentence || !currentSentence.id) {
            alert('Veuillez d\'abord charger une phrase à traduire');
            return;
        }
        const targetLanguageId = targetLanguageSelect.value;
        const translatedText = userTranslationTextarea.value.trim();

        if (!targetLanguageId) {
            alert('Veuillez sélectionner une langue cible');
            return;
        }

        if (!translatedText) {
            alert('Veuillez saisir votre traduction');
            return;
        }
        
        if (!currentUserId) {
            alert('Utilisateur non identifié');
            return;
        }
         if (!currentUserId) {
            alert('Utilisateur non identifié');
            return;
        }

        let audioResult = null;
        //uploader l'audio s'il existe 
        if (audioBlob) {
            try {
                console.log(' Upload de l\'audio...');
                audioResult = await uploadAudio();
                console.log(' Audio uploadé:', audioResult);
            } catch (audioError) {
                // console.warn(' Erreur upload audio, continuation sans audio:', audioError);
                // Continuer sans audio si l'upload échoue
                console.log(' Erreur upload audio, continuation sans audio:', audioError);

            }
        }
        //  Envoyer la traduction texte pour le lier a l'audio
        const translationData = {
            target_language_id: targetLanguageId,
            translations_data: {
                sentence_id: currentSentence.id,
                translated_text: translatedText,
                user_id: currentUserId,
                audio_id: audioResult ? audioResult.audio_id : null // Lier l'audio si upload réussi
            }
        };
        console.log(' Envoi traduction texte:', translationData);
        
        // Désactiver le bouton pendant l'envoi
        submitTranslationButton.disabled = true;
        submitTranslationButton.textContent = 'Envoi en cours...';
        
        // Préparer les données pour l'API - STRUCTURE CORRIGÉE
        const requestData = {
            target_language_id: targetLanguageId,
            translations_data: {
                sentence_id: currentSentence.id,
                translated_text: translatedText,
                user_id: currentUserId
                // Retirez audio_blob pour l'instant pour tester
            }
        };
        
        console.log('Données à envoyer:', JSON.stringify(requestData, null, 2));
        
        //  Envoyer à l'API
        const response = await fetch('http://localhost:5000/translations', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        console.log('Status de la réponse:', response.status);
        
        // Gestion des erreurs HTTP
        if (!response.ok) {
            let errorMessage = `Erreur serveur: ${response.status} `;
            try {
                const errorData = await response.json();
                errorMessage += errorData.error || errorData.message || '';
            } catch (e) {
                const errorText = await response.text();
                errorMessage += errorText || '';
            }
            throw new Error(errorMessage);
        }
        
        const result = await response.json();
        console.log('Réponse du serveur:', result);
        
        // SUCCÈS !
        alert(' Traduction enregistrée avec succès !');
        
        // Réinitialiser le formulaire
        resetForm();
        
        // Recharger une nouvelle phrase
        await loadRandomUntranslatedSentence();
        
    } catch (error) {
        alert(` Erreur: ${error.message}`);
    } finally {
        // Réactiver le bouton
        submitTranslationButton.disabled = false;
        submitTranslationButton.textContent = 'validation de la traduction';
    }
}

// Fonction pour réinitialiser le formulaire
function resetForm() {
    userTranslationTextarea.value = '';
    audioBlob = null;
    audioUrl = null;
    
    if (audioElement) {
        audioElement.pause();
        audioElement.src = '';
        audioElement.currentTime = 0;
    }
    
    stopVisualization();
    if (recordingStatusElement) recordingStatusElement.textContent = '';
    
    audioCurrentTime = 0;
    audioDuration = 0;
    updateAudioTimeDisplay();
    updateAudioControlsState();
}


function onLanguageChange() {
    console.log('Langue changée:', targetLanguageSelect?.value);
}

// ===== CONFIGURATION ÉVÉNEMENTS =====
function setupEventListeners() {
    console.log('Configuration des écouteurs...');
    
    if (startRecordingButton) {startRecordingButton.addEventListener('click', startRecording); console.log('Bouton startRecording lié')};
    
    if (stopRecordingButton) {stopRecordingButton.addEventListener('click', stopRecording); console.log('Bouton stopRecording lié')};
    
    if (playButton) {playButton.addEventListener('click', playRecording); console.log('Bouton play lié')};
    
    if (pauseButton) {pauseButton.addEventListener('click', pauseRecording); console.log('Bouton pause lié')};
    
    if (replayButton) {replayButton.addEventListener('click', replayRecording); console.log('Bouton replay lié')};

    if(deleteButton) {deleteButton.addEventListener('click', deleteRecording) ; console.log('Boutton delete lie')}
    
    if (submitTranslationButton) {submitTranslationButton.addEventListener('click', submitTranslation);console.log('Bouton submit lié')};
    
    if (targetLanguageSelect) {targetLanguageSelect.addEventListener('change', onLanguageChange);console.log('Select langue lié')};

    if (submitTranslationButton) {submitTranslationButton.addEventListener('click', submitTranslation); console.log('Bouton submit lié')};
}

//  --- intialisation principale 
document.addEventListener('DOMContentLoaded', function(){
    console.log(' initialisation de la page');

    // innitialisation des elements DOM
    // initializeDOMElements();

    // verification des user session
    checkUserSession();

    // recuperation de l'id pour les sentences
    const urlParams = new URLSearchParams(window.location.search);
    currentUserId = urlParams.get('user_id') || localStorage.getItem('user_id');
    console.log('User ID:', currentUserId);

    //charger les donnees si user existe
    if (currentUserId) {
        console.log('Chargement des données pour user:', currentUserId);
        loadLanguages();
        loadRandomUntranslatedSentence();
        setupEventListeners();
        initAudioVisualization();
    } else {
        console.error('Aucun User ID trouvé');
        if (currentSentenceElement) {
            currentSentenceElement.textContent = 'Veuillez vous connecter';
        }
    }

     //  Initialiser le temps audio
    const audioTimeElement = document.getElementById('audio-time');
    if (audioTimeElement) {
        audioTimeElement.textContent = '0:00 / 0:00';
    }

    
});

