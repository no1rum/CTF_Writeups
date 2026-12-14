<?php
error_reporting(0);

class SixSeven {
    public $data = null;

    public function __construct($data = null) {
        $this->data = $data;
    }

    public function __destruct() {
        if (
            is_array($this->data) &&
            isset($this->data['params'], $this->data['command']) &&
            $this->data['params'] === 'loveiswar'
        ) {
            system($this->data['command']);
        }
    }
}

class Wish {
    public $name;
    public $wish;

    public function __construct($name, $wish) {
        $this->name = $name;
        $this->wish = $wish;
    }
}

$output = null;
$error = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = (string) ($_POST['name'] ?? '');
    $wish = (string) ($_POST['wish'] ?? '');

    if (strpos($name . $wish, 'S:') !== false) {
        $error = 'Unsupported serialization format.';
    } else {
        $wishData = serialize(new Wish($name, $wish));

        # I dont like devobass
        $wishData = str_replace('devobass', 'idontlikethis', $wishData);

        try {
            $output = unserialize($wishData);
        } catch (Throwable $exception) {
            $error = $exception->getMessage();
        }

        if ($output === false) {
            $error = 'Who are you? :(';
        }
    }
}
?>

<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>:3</title>
    <style>
        .wish-card {
            position: relative;
            width: 340px;
            min-height: 220px;
            margin-top: 20px;
            padding: 70px 24px 28px;
            box-sizing: border-box;
            overflow: hidden;
            border-radius: 18px;
            background: radial-gradient(ellipse at top, #1b2a5c 0%, #0b1026 60%, #05060f 100%);
            box-shadow: 0 10px 40px rgba(40, 60, 160, .45);
            color: #f4f1ff;
            text-align: center;
            font-family: Georgia, serif;
            animation: card-in .9s cubic-bezier(.2, .8, .3, 1.2) both, card-float 6s ease-in-out .9s infinite;
        }
        .wish-card .sky span {
            position: absolute;
            width: 2px;
            height: 2px;
            border-radius: 50%;
            background: #fff;
            animation: twinkle 2.4s ease-in-out infinite;
        }
        .wish-card .shooting {
            position: absolute;
            top: 18px;
            left: -40%;
            width: 90px;
            height: 2px;
            background: linear-gradient(90deg, rgba(255,255,255,0), #fff);
            border-radius: 2px;
            transform: rotate(-18deg);
            animation: shoot 4s ease-in 1.2s infinite;
        }
        .wish-card .big-star {
            position: absolute;
            top: 14px;
            left: 50%;
            font-size: 42px;
            line-height: 1;
            color: #ffe27a;
            transform: translateX(-50%);
            text-shadow: 0 0 12px #ffd23f, 0 0 28px #ffb300;
            animation: glow 2s ease-in-out infinite;
        }
        .wish-card .wish-text {
            position: relative;
            margin: 0;
            font-size: 18px;
            line-height: 1.5;
            white-space: pre-wrap;
            word-break: break-word;
            opacity: 0;
            animation: text-in 1.2s ease .6s forwards;
        }
        @keyframes card-in {
            from { opacity: 0; transform: translateY(30px) scale(.9); }
            to   { opacity: 1; transform: none; }
        }
        @keyframes card-float {
            0%, 100% { transform: translateY(0); }
            50%      { transform: translateY(-6px); }
        }
        @keyframes twinkle {
            0%, 100% { opacity: .2; transform: scale(.8); }
            50%      { opacity: 1;  transform: scale(1.6); }
        }
        @keyframes shoot {
            0%   { left: -40%; top: 18px; opacity: 0; }
            10%  { opacity: 1; }
            40%  { left: 110%; top: 70px; opacity: 0; }
            100% { left: 110%; top: 70px; opacity: 0; }
        }
        @keyframes glow {
            0%, 100% { transform: translateX(-50%) scale(1) rotate(0deg); opacity: .85; }
            50%      { transform: translateX(-50%) scale(1.15) rotate(8deg); opacity: 1; }
        }
        @keyframes text-in {
            from { opacity: 0; letter-spacing: 4px; filter: blur(4px); }
            to   { opacity: 1; letter-spacing: normal; filter: none; }
        }
    </style>
</head>
<body>
<main>
    <h1>Wishing Well *too lazy for UI so i slopped</h1>

    <form method="post">
        <label for="name">What is your name :</label>
        <input id="name" name="name" placeholder="your name" value="<?= htmlspecialchars($_POST['name'] ?? '', ENT_QUOTES, 'UTF-8') ?>">
        <br>
        <label for="wish">Your wish :</label>
        <br>
        <textarea id="wish" name="wish" placeholder="I wish..."><?= htmlspecialchars($_POST['wish'] ?? '', ENT_QUOTES, 'UTF-8') ?></textarea>
        <br>
        <button type="submit">Make a wish</button>
    </form>

    <?php if ($error !== null): ?>
        <pre><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></pre>
    <?php elseif ($output instanceof Wish): ?>
        <div class="wish-card">
            <div class="sky">
                <?php for ($i = 1; $i <= 28; $i++): ?>
                    <span style="left: <?= ($i * 37) % 100 ?>%; top: <?= ($i * 53) % 100 ?>%; animation-delay: <?= ($i * 0.37) % 2.4 ?>s;"></span>
                <?php endfor; ?>
            </div>
            <div class="shooting"></div>
            <div class="big-star">&#9733;</div>
            <p class="wish-text"><?= is_string($output->wish) ? htmlspecialchars($output->wish, ENT_QUOTES, 'UTF-8') : '&#10024;' ?></p>
        </div>
    <?php endif; ?>
</main>
</body>
</html>
