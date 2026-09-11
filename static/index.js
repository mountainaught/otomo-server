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
        console.log(data);
    } catch {
        return; // ignore non-JSON messages (like your text echo)
    }

    if (data.type === "status") {
        document.getElementById(data.id).textContent = data.value;
    } else if (data.type === "lns") {
        document.getElementById("subsys-gps-lat").textContent = data.lat.toFixed(5);
        document.getElementById("subsys-gps-lon").textContent = data.lon.toFixed(5);
        document.getElementById("subsys-gps-alt").textContent = data.alt.toFixed(2);
        document.getElementById("subsys-gps-spd").textContent = data.spd.toFixed(2);
        document.getElementById("status-gps").textContent = data.fix === 1 ? "OK" : "NOFIX";
    } else if (data.type === "esp") {

    } else if (data.type === "cmd") {
        let cmd_log = document.getElementById('subsys-cmd-log')
        let timestamp = new Date().toTimeString().slice(0, 8);
        let cmd_item = `[${timestamp}] ${data.value}\n`;

        cmd_log.value += cmd_item;
        cmd_log.scrollTop = cmd_log.scrollHeight;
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