using UnityEngine;

namespace Lessons.M3.Y4
{
    public class DinoController : MonoBehaviour
    {
        public float speed = 5f;
        public float jumpForce = 5f;
        public float rayDistance = 1.1f;

        private Rigidbody rb;
        private bool isGrounded;
        private GameController gc;

        private void Awake()
        {
            rb = GetComponent<Rigidbody>();
            gc = FindAnyObjectByType<GameController>();
        }

        private void Update()
        {
            if (!gc.isGameOver)
            {
                transform.position += Vector3.right * speed * Time.deltaTime;

                Debug.DrawRay(transform.position, Vector3.down * rayDistance, Color.red, 0f, false);
                isGrounded = Physics.Raycast(transform.position, Vector3.down, rayDistance);

                bool jumpPressed = Input.GetKeyDown(KeyCode.Space) || Input.GetMouseButtonDown(0);
                if (isGrounded && jumpPressed)
                {
                    Jump();
                }
            }
        }

        private void Jump()
        {
            rb.linearVelocity = new Vector3(0, jumpForce, 0);
        }
    }
}

