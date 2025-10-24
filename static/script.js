const langSelect = document.getElementById('lang-select');
const recordButton = document.getElementById('record-button');
const stopButton = document.getElementById('stop-button');
const playButton = document.getElementById('play-audio');
const loadingDiv = document.getElementById('loading');
const resultsDiv = document.getElementById('results');
const likeButton = document.getElementById('like-button');
const dislikeButton = document.getElementById('dislike-button');
const audioFileInput = document.getElementById('audio-file');
const uploadButton = document.getElementById('upload-button');
const textInput = document.getElementById('text-input'); // NEW
const submitTextButton = document.getElementById('submit-text-button'); // NEW

let mediaRecorder;
let audioChunks = [];
let recipeAudioURL = '';
let currentHistoryId = null;

// Enable buttons based on language selection
langSelect.addEventListener('change', () => {
    if (langSelect.value !== "") {
        recordButton.disabled = false;
        uploadButton.disabled = false;
        submitTextButton.disabled = false; // NEW
    } else {
        recordButton.disabled = true;
        uploadButton.disabled = true;
        submitTextButton.disabled = true; // NEW
    }
});

recordButton.onclick = () => {
    if (langSelect.value === "") {
        alert("Please select a language first.");
        return;
    }
    // All recording logic remains the same
    navigator.mediaDevices.getUserMedia({ audio: true })
        .then(stream => {
            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.start();
            recordButton.disabled = true;
            stopButton.disabled = false;
            uploadButton.disabled = true;
            submitTextButton.disabled = true; // NEW
            playButton.disabled = true;
            likeButton.style.display = 'none';
            dislikeButton.style.display = 'none';
            resultsDiv.style.display = 'none';
            loadingDiv.style.display = 'block';
            audioChunks = [];
            mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
            mediaRecorder.onstop = () => {
                const audioBlob = new Blob(audioChunks, { 'type': 'audio/wav' });
                sendDataToServer(audioBlob, 'audio');
                recordButton.disabled = false;
                stopButton.disabled = true;
                uploadButton.disabled = false;
                submitTextButton.disabled = false; // NEW
            };
        });
};

stopButton.onclick = () => {
    mediaRecorder.stop();
    recordButton.disabled = false;
    stopButton.disabled = true;
    uploadButton.disabled = false;
    submitTextButton.disabled = false; // NEW
};

uploadButton.onclick = () => {
    if (langSelect.value === "") {
        alert("Please select a language first.");
        return;
    }
    const file = audioFileInput.files[0];
    if (file) {
        sendDataToServer(file, 'audio');
        recordButton.disabled = true;
        uploadButton.disabled = true;
        submitTextButton.disabled = true; // NEW
    } else {
        alert("Please select a .wav or .mp3 file to upload.");
    }
};

// NEW: Submit text button logic
submitTextButton.onclick = () => {
    if (langSelect.value === "") {
        alert("Please select a language first.");
        return;
    }
    const text = textInput.value;
    if (text) {
        sendDataToServer(text, 'text');
        recordButton.disabled = true;
        uploadButton.disabled = true;
        submitTextButton.disabled = true;
    } else {
        alert("Please enter some text.");
    }
};

// Centralized function to send data to the server (UPDATED)
function sendDataToServer(dataToSend, dataType) {
    const formData = new FormData();
    if (dataType === 'audio') {
        formData.append('audio', dataToSend, 'input.wav');
    } else { // It's text
        formData.append('text', dataToSend); // Send the text directly
    }
    formData.append('lang', langSelect.value);
    
    // Hide and show UI elements
    playButton.disabled = true;
    likeButton.style.display = 'none';
    dislikeButton.style.display = 'none';
    resultsDiv.style.display = 'none';
    loadingDiv.style.display = 'block';

    fetch('/', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        loadingDiv.style.display = 'none';
        if (data.error) {
            alert(data.error);
            return;
        }
        
        document.getElementById('emotion-display').innerText = data.emotion;
        document.getElementById('recipe-title').innerText = data.recipe.title;
        document.getElementById('recipe-description').innerText = data.recipe.description;
        document.getElementById('recipe-details-label').innerText = data.recipe.details_label;
        
        const ingredientsList = document.getElementById('ingredients-list');
        ingredientsList.innerHTML = '';
        data.recipe.details.ingredients.forEach(item => {
            const li = document.createElement('li');
            li.innerText = item;
            ingredientsList.appendChild(li);
        });

        const stepsList = document.getElementById('steps-list');
        stepsList.innerHTML = '';
        data.recipe.details.steps.forEach(step => {
            const li = document.createElement('li');
            li.innerText = step;
            stepsList.appendChild(li);
        });

        document.getElementById('calories').innerText = data.recipe.calories;
        
        recipeAudioURL = data.recipe.audio_url;
        currentHistoryId = data.history_id;
        
        if (recipeAudioURL) {
            playButton.disabled = false;
        }

        likeButton.style.display = 'inline';
        dislikeButton.style.display = 'inline';
        resultsDiv.style.display = 'block';
    })
    .catch(error => {
        loadingDiv.style.display = 'none';
        alert('An error occurred. Please try again.');
        console.error('Fetch error:', error);
    });
}

playButton.onclick = () => {
    const audio = new Audio(recipeAudioURL);
    audio.play();
};

likeButton.onclick = () => {
    sendFeedback('like');
};

dislikeButton.onclick = () => {
    sendFeedback('dislike');
};

function sendFeedback(feedback) {
    if (currentHistoryId) {
        fetch('/history', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                id: currentHistoryId,
                feedback: feedback
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                alert('Thank you for your feedback!');
                likeButton.disabled = true;
                dislikeButton.disabled = true;
            }
        });
    }
}