<?php

class Notifier {
  public function send(User $user) {
    $email = $user->getEmail();
    mail($email, "Welcome", "Hello!");
  }
}