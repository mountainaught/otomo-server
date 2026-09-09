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

    if (data.type === "status") {
        document.getElementById(data.id).textContent = data.value;
    } else if (data.type === "position") {
        document.getElementById("subsys-gps-lat").textContent = data.gps-lat.toFixed(6);
        document.getElementById("subsys-gps-lon").textContent = data.gps-lon.toFixed(6);
        document.getElementById("subsys-gps-alt").textContent = data.gps-alt.toFixed(2);
        document.getElementById("subsys-gps-spd").textContent = data.gps-alt.toFixed(2);
    } else if (data.type === "esp") {

    } else if (data.type === "cmd") {
        let messages = document.getElementById('command-log')
        let new_list_element = document.createElement('li')
        let new_cmd = document.createTextNode(data.value)
        new_list_element.appendChild(new_cmd)
        messages.appendChild(new_list_element)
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