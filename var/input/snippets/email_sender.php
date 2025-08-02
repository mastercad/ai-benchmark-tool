<?php

class EmailSender {
    private $mailer;

    public function send($user, $subject, $body) {
        mail($user->getEmail(), $subject, $body);
    }
}
