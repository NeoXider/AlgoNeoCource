using UnityEngine;

namespace Lessons.M3.Y3
{
    public class ObstacleTrigger : MonoBehaviour
    {
        void Start()
        {
            Destroy(gameObject, 10f);
        }

        void OnTriggerEnter(Collider other)
        {
            Debug.Log("Столкновение с препятствием!");
        }
    }
}

