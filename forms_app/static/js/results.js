function get_section(section) {
    let request = new XMLHttpRequest()
    request.onload = function() {
        let content = document.querySelector(".form-main-content")
        content.innerHTML = request.responseText
    }
    request.open("GET", `sections/${section}`, true)
    request.send()
}

let buttons = document.querySelectorAll(".form-main-navigation-button")
for (let button of buttons) {
    button.addEventListener("click", function () { get_section(button.value) } )
}