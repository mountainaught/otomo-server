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
    let msg;
    try {
        msg = JSON.parse(event.data);
    } catch {
        return;
    }

    if (msg.type === "status") {
        document.getElementById(msg.id).textContent = msg.data;
    } else if (msg.type === "lns") {
        let lns_data = msg.data;

        document.getElementById("subsys-gps-lat").textContent = lns_data.lat.toFixed(5);
        document.getElementById("subsys-gps-lon").textContent = lns_data.lon.toFixed(5);
        document.getElementById("subsys-gps-alt").textContent = lns_data.alt.toFixed(2);
        document.getElementById("subsys-gps-spd").textContent = lns_data.spd.toFixed(2);
        document.getElementById("status-gps").textContent = lns_data.fix === 1 ? "OK" : "NOFIX";
    } else if (msg.type === "esp") {

    } else if (msg.type === "cmd") {
        let cmd_log = document.getElementById('subsys-cmd-log')
        let timestamp = new Date().toTimeString().slice(0, 8);
        let cmd_item = `[${timestamp}] ${msg.data.toString()}\n`;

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