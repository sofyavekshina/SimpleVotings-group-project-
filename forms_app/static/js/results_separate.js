{
    let find_button = document.querySelector(".form-main-content-separate-search-button")
    let find_field = document.querySelector(".form-main-content-separate-search-input")

    find_button.addEventListener("click", function() {
        load_section(`sections/separate/?condition=${encodeURIComponent(find_field.value)}`)
    })
}