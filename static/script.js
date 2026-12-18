
function showHint() {
    const hint = document.getElementById("hint-text");

    if (hint) {
        hint.style.display = "block";
    }
}

let timeLeft = 60;

const timerElement = document.getElementById("timer");
const answerForm = document.getElementById("answer-form");

if (timerElement && answerForm) {
    const countdown = setInterval(function () {
        timeLeft--;

        timerElement.textContent = timeLeft;

        if (timeLeft <= 0) {
            clearInterval(countdown);

            timerElement.textContent = "Time Up!";

            answerForm.querySelector("button").disabled = true;
            answerForm.querySelector("input").disabled = true;
        }
    }, 1000);
}
