using UnityEngine;

namespace Lessons.M5.Y2
{
    public class CrossbowShooter : MonoBehaviour
    {
        public GameObject boltPrefab;
        public Transform shootPoint;
        public float shootInterval = 0.5f;

        private float timer;

        // Вызывается каждый кадр
        void Update()
        {
            timer += Time.deltaTime;

            // Арбалет стреляет сам, как только прошла пауза
            if (timer >= shootInterval)
            {
                timer = 0f;
                Shoot();
            }
        }

        // Создаёт стрелу в точке выстрела
        private void Shoot()
        {
            Instantiate(boltPrefab, shootPoint.position, transform.rotation);
        }
    }
}
