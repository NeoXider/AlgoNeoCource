using UnityEngine;

namespace Lessons.M5.Y2
{
    public class EnemyUnit : MonoBehaviour
    {
        public int maxHealth = 3;
        public float moveSpeed = 1.2f;

        private int currentHealth;

        // Вызывается один раз при появлении врага
        void Start()
        {
            currentHealth = maxHealth;
        }

        // Вызывается каждый кадр
        void Update()
        {
            // Идём вниз, к стене
            transform.position += Vector3.down * moveSpeed * Time.deltaTime;
        }

        // Получает урон от стрелы
        public void TakeDamage(int damage)
        {
            // Уже побеждённый враг урон не получает
            if (currentHealth <= 0)
            {
                return;
            }

            currentHealth -= damage;

            if (currentHealth <= 0)
            {
                Die();
            }
        }

        // Гибель врага
        private void Die()
        {
            Destroy(gameObject);
        }
    }
}
