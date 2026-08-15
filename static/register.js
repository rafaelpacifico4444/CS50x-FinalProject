// STRONG PASSWORD STYLE

let password = document.querySelector('#password')
password.addEventListener('input', function() {
    inputPassword = password.value;

    // there is number?
    if (/\d/.test(inputPassword) == true){
        let li1 = document.querySelector('#li1');
        li1.style.color = '#17c473';
    } else {
        let li1 = document.querySelector('#li1');
        li1.style.color = '';
    }

    // there are upper case letters?
    if (/[A-Z]/.test(inputPassword) == true){
        let li2 = document.querySelector('#li2');
        li2.style.color = '#17c473';
    } else {
        let li2 = document.querySelector('#li2');
        li2.style.color = '';
    }

    // there are simbols?
    const regexLi3 = /(?![<>"'&;\\#--])\W/g; // todos os símbolos menos os perigosos
    if (regexLi3.test(inputPassword) == true){
        let li3 = document.querySelector('#li3');
        li3.style.color = '#17c473';
    } else {
        let li3 = document.querySelector('#li3');
        li3.style.color = ''; 
    }
    
    // at least 8 caracteres?
    if (inputPassword.length >= 8){
        let li4 = document.querySelector('#li4');
        li4.style.color = '#17c473';
    } else {
        let li4 = document.querySelector('#li4');
        li4.style.color = ''; 
    }

    // no dangerous caracter?
    const regexLi5 = /[<>"'&;\\#--]/;;
    if (regexLi5.test(inputPassword) == true){
        let li5 = document.querySelector('#li5');
        li5.style.color = '#570D15';
    } else {
        let li5 = document.querySelector('#li5');
        li5.style.color = ''; 
    }
});