<?php

header('Content-Type: application/json; charset=utf-8');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode([
        'success' => false,
        'message' => 'Metodo no permitido.'
    ]);
    exit;
}

function clean_input($value)
{
    return trim(filter_var($value, FILTER_SANITIZE_SPECIAL_CHARS));
}

$name = clean_input($_POST['name'] ?? '');
$email = filter_var($_POST['email'] ?? '', FILTER_SANITIZE_EMAIL);
$phone = clean_input($_POST['phone'] ?? '');
$service = clean_input($_POST['service'] ?? '');
$message = clean_input($_POST['message'] ?? '');

$errors = [];

if (strlen($name) < 3) {
    $errors['name'] = 'El nombre es obligatorio.';
}

if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    $errors['email'] = 'El correo electronico no es valido.';
}

if (strlen($phone) < 8) {
    $errors['phone'] = 'El telefono no es valido.';
}

$allowedServices = [
    'Masaje relajante',
    'Facial hidratante',
    'Masaje terapeutico',
    'Exfoliacion corporal'
];

if (!in_array($service, $allowedServices, true)) {
    $errors['service'] = 'Selecciona un servicio valido.';
}

if (strlen($message) < 10) {
    $errors['message'] = 'El mensaje debe tener al menos 10 caracteres.';
}

if (!empty($errors)) {
    http_response_code(422);
    echo json_encode([
        'success' => false,
        'message' => 'Por favor revisa los datos del formulario.',
        'errors' => $errors
    ]);
    exit;
}

$to = 'hola@armoniayserenidadspa.com';
$subject = 'Nueva solicitud desde Armonía y Serenidad Spa';
$body = "Nombre: {$name}\n";
$body .= "Correo: {$email}\n";
$body .= "Telefono: {$phone}\n";
$body .= "Servicio: {$service}\n";
$body .= "Mensaje:\n{$message}\n";

$headers = [];
$headers[] = 'MIME-Version: 1.0';
$headers[] = 'Content-Type: text/plain; charset=UTF-8';
$headers[] = "From: Armonía y Serenidad Spa <no-reply@armoniayserenidadspa.com>";
$headers[] = "Reply-To: {$email}";

$sent = mail($to, $subject, $body, implode("\r\n", $headers));

if ($sent) {
    echo json_encode([
        'success' => true,
        'message' => 'Gracias por contactarnos. Te responderemos pronto para confirmar tu cita.'
    ]);
    exit;
}

$logLine = sprintf(
    "[%s] Nombre: %s | Email: %s | Telefono: %s | Servicio: %s | Mensaje: %s%s",
    date('Y-m-d H:i:s'),
    $name,
    $email,
    $phone,
    $service,
    str_replace(["\r", "\n"], ' ', $message),
    PHP_EOL
);

@file_put_contents(__DIR__ . '/leads.log', $logLine, FILE_APPEND | LOCK_EX);

echo json_encode([
    'success' => true,
    'message' => 'Recibimos tu solicitud. Si el correo no esta configurado en el servidor, queda guardada en el sistema.'
]);