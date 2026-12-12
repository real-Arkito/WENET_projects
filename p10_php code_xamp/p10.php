<?php
header('Content-Type: application/json; charset=utf-8');


$required = ['x1', 'y1', 'x2', 'y2'];
foreach ($required as $param) {
    if (!isset($_GET[$param]) || !is_numeric($_GET[$param])) {
        http_response_code(400);
        echo json_encode([
            'error' => "Parameter '$param' is missing or not a valid number.",
            'example' => 'http://localhost/p10/distance.php?x1=10&y1=20&x2=13&y2=24'
        ], JSON_PRETTY_PRINT);
        exit;
    }
}

$x1 = (float) $_GET['x1'];
$y1 = (float) $_GET['y1'];
$x2 = (float) $_GET['x2'];
$y2 = (float) $_GET['y2'];


$dx = $x2 - $x1;
$dy = $y2 - $y1;
$distance = sqrt(($dx * $dx) + ($dy * $dy));

echo json_encode([
    'point1' => ['x' => $x1, 'y' => $y1],
    'point2' => ['x' => $x2, 'y' => $y2],
    'distance' => round($distance, 6)
], JSON_PRETTY_PRINT);