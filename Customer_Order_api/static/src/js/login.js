async function loginUser(event) {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    const response = await fetch("/api/customer/login", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            email: email,
            password: password
        })
    });

    const data = await response.json();
    console.log(data);

    if (data.status === "success") {
        alert("Login successful!");
        window.location.href = "/customer/dashboard";
    } else {
        alert("Login failed: " + data.message);
    }
}
