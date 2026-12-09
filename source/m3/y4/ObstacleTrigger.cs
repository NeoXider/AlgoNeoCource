using UnityEngine;

namespace Lessons.M3.Y4
{
    public class ObstacleTrigger : MonoBehaviour
    {
        void Start()
        {
            Destroy(gameObject, 10f);
        }

        void OnTriggerEnter(Collider other)
        {
            GameController gc = FindAnyObjectByType<GameController>();
            gc.GameOver();
        }
    }
}

