let options = document.querySelectorAll(".form-main-content-general-question-options-list-item")
for (let option of options) {
    option.addEventListener("mousemove", function(event) {
        let voted_div = option.querySelector(".form-main-content-general-question-options-list-item-voted")
        voted_div.style.left = `${event.pageX + 1}px`
        voted_div.style.top = `${event.pageY + 1}px`
        console.log(voted_div.style.margin)
    })
}