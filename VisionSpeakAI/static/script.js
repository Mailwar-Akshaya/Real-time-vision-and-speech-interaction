document.addEventListener("DOMContentLoaded", function () {

    const video = document.getElementById("video");
    const responseText = document.getElementById("response");
    const sendBtn = document.getElementById("sendBtn");
    const speakBtn = document.getElementById("speakBtn");

    console.log("Elements:", video, sendBtn, speakBtn);

    // Start Camera
    navigator.mediaDevices.getUserMedia({ video: true })
        .then(stream => {
            video.srcObject = stream;
        })
        .catch(err => {
            console.error("Camera error:", err);
        });

    function captureImage() {
        const canvas = document.createElement("canvas");
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(video, 0, 0);
        return canvas.toDataURL("image/jpeg");
    }

    sendBtn.addEventListener("click", function () {

        responseText.innerText = "Thinking...";

        const image = captureImage();
        const prompt = document.getElementById("prompt").value;

        fetch("/ask_ai", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                image: image,
                prompt: prompt
            })
        })
        .then(res => res.json())
        .then(data => {

            const aiText = data.response;

            responseText.innerText = "AI: " + aiText;

            // Text to Speech
            const speech = new SpeechSynthesisUtterance(aiText);
            speech.lang = "en-US";
            speech.rate = 1;
            speech.pitch = 1;

            window.speechSynthesis.speak(speech);

        })
        .catch(err => {
            console.error(err);
            responseText.innerText = "Error connecting to AI.";
        });
    });

});