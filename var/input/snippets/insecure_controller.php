<?php

public function resetPassword(Request $request) {
  $user = $this->getDoctrine()->getRepository(User::class)->findOneBy(['email' => $_POST['email']]);
  if ($user) {
    $user->setPassword("123456");
    $em = $this->getDoctrine()->getManager();
    $em->flush();
  }
  return new Response("Done");
}
