/*
const targetList = document.getElementById("targetList");
const sendButton = document.getElementById("sendButton");

let selectedTarget = null;

function updateTargets(targets) {
    targetList.innerHTML = "";

    for (const name of targets) {
        const item = document.createElement("div");

        item.className = "target-item";
        item.textContent = name;

        item.addEventListener("click", () => {
            // Remove previous selection
            document
                .querySelectorAll(".target-item.selected")
                .forEach(el => el.classList.remove("selected"));

            // Select this one
            item.classList.add("selected");
            selectedTarget = name;
        });

        targetList.appendChild(item);
    }
}

sendButton.addEventListener("click", () => {
    if (selectedTarget === null) {
        return;
    }

    websocket.send(selectedTarget);
});

*/

const ws = new WebSocket(`ws://${location.host}/ws`);

ws.onmessage = (event) => {
    let data;
    try {
        data = JSON.parse(event.data);
    } catch {
        return; // ignore non-JSON messages (like your text echo)
    }

    if (data.type === "position") {
        document.getElementById("lat").textContent = data.lat.toFixed(6);
        document.getElementById("lon").textContent = data.lon.toFixed(6);
    } else if (data.type === "cmd") {
        var messages = document.getElementById('command-log')
        var new_list_element = document.createElement('li')
        var new_cmd = document.createTextNode(data.value)
        new_list_element.appendChild(new_cmd)
        messages.appendChild(new_list_element)
    } else if (data.type === "status") {

    } else if (data.type === "esp") {

    }
};

document.body.addEventListener('click', (event) => {
    if (event.target.matches('button[data-id]')) {
        const cmd = event.target.dataset.id;
        ws.send(cmd);
        event.preventDefault();
    }
});

ws.onclose = () => {
    console.log("WebSocket closed");
};